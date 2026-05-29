from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from werkzeug.security import generate_password_hash
from database import db_cursor, row_to_dict, rows_to_list

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")

ROLES_ADMIN = {"super_admin", "admin_agence"}


def _require_admin(min_role="admin_agence"):
    claims = get_jwt()
    role = claims.get("role")
    if min_role == "super_admin" and role != "super_admin":
        return None, jsonify({"erreur": "Accès réservé au super administrateur"}), 403
    if role not in ROLES_ADMIN:
        return None, jsonify({"erreur": "Accès refusé"}), 403
    return claims, None, None


# --- Utilisateurs ---

@admin_bp.get("/utilisateurs")
@jwt_required()
def liste_utilisateurs():
    claims, err, code = _require_admin()
    if err:
        return err, code

    role_filter = request.args.get("role")
    agence_filter = request.args.get("agence_id", type=int)
    with db_cursor() as cur:
        conditions = ["1=1"]
        params = []
        if role_filter:
            conditions.append("u.role = ?")
            params.append(role_filter)
        if agence_filter:
            conditions.append("u.agence_id = ?")
            params.append(agence_filter)
        elif claims.get("role") == "admin_agence":
            conditions.append("u.agence_id = ?")
            params.append(claims.get("agence_id"))

        where = " AND ".join(conditions)
        cur.execute(
            f"""SELECT u.id, u.email, u.role, u.prenom, u.nom, u.telephone, u.actif, u.created_at,
                       a.nom AS agence_nom
                FROM utilisateurs u LEFT JOIN agences a ON u.agence_id = a.id
                WHERE {where} ORDER BY u.created_at DESC""",
            params
        )
        return jsonify(rows_to_list(cur.fetchall())), 200


@admin_bp.post("/utilisateurs")
@jwt_required()
def creer_utilisateur():
    claims, err, code = _require_admin()
    if err:
        return err, code

    data = request.get_json(silent=True) or {}
    required = ["email", "mot_de_passe", "prenom", "nom", "role"]
    if not all(data.get(f) for f in required):
        return jsonify({"erreur": "Champs obligatoires manquants"}), 400

    roles_autorises = {"client", "agent"}
    if claims.get("role") == "super_admin":
        roles_autorises = {"client", "agent", "admin_agence", "super_admin"}
    if data["role"] not in roles_autorises:
        return jsonify({"erreur": "Rôle non autorisé"}), 403

    with db_cursor() as cur:
        cur.execute("SELECT id FROM utilisateurs WHERE email = ?", (data["email"].lower(),))
        if cur.fetchone():
            return jsonify({"erreur": "Email déjà utilisé"}), 409
        cur.execute(
            "INSERT INTO utilisateurs (email, mot_de_passe, role, prenom, nom, telephone, agence_id) VALUES (?,?,?,?,?,?,?)",
            (data["email"].lower(), generate_password_hash(data["mot_de_passe"]),
             data["role"], data["prenom"], data["nom"],
             data.get("telephone"), data.get("agence_id"))
        )
        return jsonify({"id": cur.lastrowid, "message": "Utilisateur créé"}), 201


@admin_bp.put("/utilisateurs/<int:user_id>")
@jwt_required()
def modifier_utilisateur(user_id):
    claims, err, code = _require_admin()
    if err:
        return err, code

    data = request.get_json(silent=True) or {}
    fields = ["prenom", "nom", "telephone", "role", "agence_id", "actif"]
    updates = {f: data[f] for f in fields if f in data}
    if not updates:
        return jsonify({"erreur": "Rien à mettre à jour"}), 400

    with db_cursor() as cur:
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        cur.execute(f"UPDATE utilisateurs SET {set_clause} WHERE id = ?", list(updates.values()) + [user_id])
    return jsonify({"message": "Utilisateur mis à jour"}), 200


@admin_bp.delete("/utilisateurs/<int:user_id>")
@jwt_required()
def desactiver_utilisateur(user_id):
    claims, err, code = _require_admin("super_admin")
    if err:
        return err, code

    with db_cursor() as cur:
        cur.execute("UPDATE utilisateurs SET actif = 0 WHERE id = ?", (user_id,))
    return jsonify({"message": "Utilisateur désactivé"}), 200


# --- Biens (vue admin) ---

@admin_bp.get("/biens")
@jwt_required()
def tous_biens():
    claims, err, code = _require_admin()
    if err:
        return err, code

    with db_cursor() as cur:
        conditions = ["1=1"]
        params = []
        if claims.get("role") == "admin_agence":
            conditions.append("b.agence_id = ?")
            params.append(claims.get("agence_id"))

        where = " AND ".join(conditions)
        cur.execute(
            f"""SELECT b.*, u.prenom || ' ' || u.nom AS agent_nom, a.nom AS agence_nom,
                       (SELECT url FROM images_biens WHERE bien_id = b.id AND est_principale = 1 LIMIT 1) AS image
                FROM biens b
                LEFT JOIN utilisateurs u ON b.agent_id = u.id
                LEFT JOIN agences a ON b.agence_id = a.id
                WHERE {where}
                ORDER BY b.created_at DESC""",
            params
        )
        return jsonify(rows_to_list(cur.fetchall())), 200


# --- Demandes (vue admin) ---

@admin_bp.get("/demandes")
@jwt_required()
def toutes_demandes():
    claims, err, code = _require_admin()
    if err:
        return err, code

    with db_cursor() as cur:
        conditions = ["1=1"]
        params = []
        if claims.get("role") == "admin_agence":
            conditions.append("b.agence_id = ?")
            params.append(claims.get("agence_id"))

        where = " AND ".join(conditions)
        cur.execute(
            f"""SELECT d.*, b.titre AS bien_titre, b.ville,
                       u.prenom || ' ' || u.nom AS agent_nom
                FROM demandes d
                JOIN biens b ON d.bien_id = b.id
                LEFT JOIN utilisateurs u ON d.agent_id = u.id
                WHERE {where}
                ORDER BY d.created_at DESC""",
            params
        )
        return jsonify(rows_to_list(cur.fetchall())), 200


@admin_bp.put("/demandes/<int:demande_id>")
@jwt_required()
def maj_statut_demande(demande_id):
    claims, err, code = _require_admin()
    if err:
        return err, code

    data = request.get_json(silent=True) or {}
    statut = data.get("statut")
    if statut not in {"nouvelle", "en_cours", "traitee", "fermee"}:
        return jsonify({"erreur": "Statut invalide"}), 400

    with db_cursor() as cur:
        cur.execute("UPDATE demandes SET statut = ? WHERE id = ?", (statut, demande_id))
    return jsonify({"message": "Statut mis à jour"}), 200


# --- Offres (vue admin) ---

@admin_bp.get("/offres")
@jwt_required()
def toutes_offres():
    claims, err, code = _require_admin()
    if err:
        return err, code

    with db_cursor() as cur:
        cur.execute(
            """SELECT o.*, b.titre AS bien_titre, b.prix AS prix_demande,
                      u.prenom || ' ' || u.nom AS client_nom, u.email AS client_email
               FROM offres o
               JOIN biens b ON o.bien_id = b.id
               JOIN utilisateurs u ON o.client_id = u.id
               ORDER BY o.created_at DESC"""
        )
        return jsonify(rows_to_list(cur.fetchall())), 200


@admin_bp.put("/offres/<int:offre_id>")
@jwt_required()
def maj_offre(offre_id):
    claims, err, code = _require_admin()
    if err:
        return err, code

    data = request.get_json(silent=True) or {}
    statut = data.get("statut")
    if statut not in {"en_attente", "acceptee", "refusee"}:
        return jsonify({"erreur": "Statut invalide"}), 400

    with db_cursor() as cur:
        cur.execute("SELECT bien_id FROM offres WHERE id = ?", (offre_id,))
        row = cur.fetchone()
        if not row:
            return jsonify({"erreur": "Offre introuvable"}), 404
        cur.execute("UPDATE offres SET statut = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (statut, offre_id))
        if statut == "acceptee":
            cur.execute("UPDATE biens SET statut = 'offre_en_cours' WHERE id = ?", (row["bien_id"],))

    return jsonify({"message": "Offre mise à jour"}), 200
