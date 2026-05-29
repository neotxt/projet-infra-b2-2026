from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from database import db_cursor, row_to_dict, rows_to_list

agencies_bp = Blueprint("agencies", __name__, url_prefix="/api/agences")


@agencies_bp.get("/")
def liste_agences():
    with db_cursor() as cur:
        cur.execute(
            """SELECT a.*,
                      COUNT(DISTINCT u.id) AS nb_agents,
                      COUNT(DISTINCT b.id) AS nb_biens
               FROM agences a
               LEFT JOIN utilisateurs u ON u.agence_id = a.id AND u.role = 'agent'
               LEFT JOIN biens b ON b.agence_id = a.id AND b.statut = 'disponible'
               GROUP BY a.id
               ORDER BY a.nom""",
        )
        return jsonify(rows_to_list(cur.fetchall())), 200


@agencies_bp.get("/<int:agence_id>")
def detail_agence(agence_id):
    with db_cursor() as cur:
        cur.execute("SELECT * FROM agences WHERE id = ?", (agence_id,))
        agence = row_to_dict(cur.fetchone())
        if not agence:
            return jsonify({"erreur": "Agence introuvable"}), 404

        cur.execute(
            """SELECT id, prenom, nom, email, telephone FROM utilisateurs
               WHERE agence_id = ? AND role IN ('agent', 'admin_agence') AND actif = 1""",
            (agence_id,)
        )
        agence["equipe"] = rows_to_list(cur.fetchall())

        cur.execute(
            """SELECT b.id, b.titre, b.prix, b.surface, b.type_bien, b.ville, b.statut,
                      (SELECT url FROM images_biens WHERE bien_id = b.id AND est_principale = 1 LIMIT 1) AS image
               FROM biens b WHERE b.agence_id = ? AND b.statut = 'disponible'
               ORDER BY b.en_vedette DESC, b.created_at DESC LIMIT 6""",
            (agence_id,)
        )
        agence["biens"] = rows_to_list(cur.fetchall())

    return jsonify(agence), 200


@agencies_bp.post("/")
@jwt_required()
def creer_agence():
    claims = get_jwt()
    if claims.get("role") != "super_admin":
        return jsonify({"erreur": "Accès refusé"}), 403

    data = request.get_json(silent=True) or {}
    required = ["nom", "adresse", "ville", "code_postal"]
    if not all(data.get(f) for f in required):
        return jsonify({"erreur": "Champs obligatoires manquants"}), 400

    with db_cursor() as cur:
        cur.execute(
            "INSERT INTO agences (nom, adresse, ville, code_postal, telephone, email, description) VALUES (?,?,?,?,?,?,?)",
            (data["nom"], data["adresse"], data["ville"], data["code_postal"],
             data.get("telephone"), data.get("email"), data.get("description"))
        )
        return jsonify({"id": cur.lastrowid, "message": "Agence créée"}), 201


@agencies_bp.put("/<int:agence_id>")
@jwt_required()
def modifier_agence(agence_id):
    claims = get_jwt()
    role = claims.get("role")
    if role not in {"super_admin", "admin_agence"}:
        return jsonify({"erreur": "Accès refusé"}), 403

    data = request.get_json(silent=True) or {}
    fields = ["nom", "adresse", "ville", "code_postal", "telephone", "email", "description"]
    updates = {f: data[f] for f in fields if f in data}
    if not updates:
        return jsonify({"erreur": "Rien à mettre à jour"}), 400

    with db_cursor() as cur:
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        cur.execute(f"UPDATE agences SET {set_clause} WHERE id = ?", list(updates.values()) + [agence_id])

    return jsonify({"message": "Agence mise à jour"}), 200
