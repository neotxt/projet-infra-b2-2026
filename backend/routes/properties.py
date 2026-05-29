from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt, verify_jwt_in_request
from database import db_cursor, row_to_dict, rows_to_list

props_bp = Blueprint("properties", __name__, url_prefix="/api/biens")

ROLES_AGENTS = {"super_admin", "admin_agence", "agent"}


def _get_claims():
    try:
        verify_jwt_in_request(optional=True)
        return get_jwt()
    except Exception:
        return {}


def _attach_images(cur, biens):
    if not biens:
        return biens
    ids = [b["id"] for b in biens]
    placeholders = ",".join("?" * len(ids))
    cur.execute(
        f"SELECT * FROM images_biens WHERE bien_id IN ({placeholders}) ORDER BY est_principale DESC, ordre",
        ids
    )
    imgs = rows_to_list(cur.fetchall())
    img_map: dict = {}
    for img in imgs:
        img_map.setdefault(img["bien_id"], []).append(img)
    for b in biens:
        b["images"] = img_map.get(b["id"], [])
    return biens


@props_bp.get("/")
def liste_biens():
    ville = request.args.get("ville", "")
    type_bien = request.args.get("type_bien", "")
    transaction = request.args.get("type_transaction", "") or request.args.get("transaction", "")
    prix_min = request.args.get("prix_min", type=float)
    prix_max = request.args.get("prix_max", type=float)
    surface_min = request.args.get("surface_min", type=float)
    pieces = request.args.get("nb_pieces", type=int)
    statut = request.args.get("statut", "disponible")
    en_vedette = request.args.get("en_vedette", type=int)
    page = max(1, request.args.get("page", 1, type=int))
    par_page = min(50, max(1, request.args.get("par_page", 12, type=int)))
    offset = (page - 1) * par_page

    conditions = ["1=1"]
    params: list = []

    if statut:
        conditions.append("b.statut = ?")
        params.append(statut)
    if ville:
        conditions.append("LOWER(b.ville) LIKE ?")
        params.append(f"%{ville.lower()}%")
    if type_bien:
        conditions.append("b.type_bien = ?")
        params.append(type_bien)
    if transaction:
        conditions.append("b.type_transaction = ?")
        params.append(transaction)
    if prix_min is not None:
        conditions.append("b.prix >= ?")
        params.append(prix_min)
    if prix_max is not None:
        conditions.append("b.prix <= ?")
        params.append(prix_max)
    if surface_min is not None:
        conditions.append("b.surface >= ?")
        params.append(surface_min)
    if pieces is not None:
        conditions.append("b.nb_pieces >= ?")
        params.append(pieces)
    if en_vedette is not None:
        conditions.append("b.en_vedette = ?")
        params.append(en_vedette)

    where = " AND ".join(conditions)

    with db_cursor() as cur:
        cur.execute(f"SELECT COUNT(*) FROM biens b WHERE {where}", params)
        total = cur.fetchone()[0]

        cur.execute(
            f"""SELECT b.*, u.prenom || ' ' || u.nom AS agent_nom, a.nom AS agence_nom
                FROM biens b
                LEFT JOIN utilisateurs u ON b.agent_id = u.id
                LEFT JOIN agences a ON b.agence_id = a.id
                WHERE {where}
                ORDER BY b.en_vedette DESC, b.created_at DESC
                LIMIT ? OFFSET ?""",
            params + [par_page, offset]
        )
        biens = rows_to_list(cur.fetchall())
        biens = _attach_images(cur, biens)

    return jsonify({
        "biens": biens,
        "total": total,
        "page": page,
        "par_page": par_page,
        "pages": (total + par_page - 1) // par_page
    }), 200


@props_bp.get("/<int:bien_id>")
def detail_bien(bien_id):
    with db_cursor() as cur:
        cur.execute(
            """SELECT b.*, u.prenom || ' ' || u.nom AS agent_nom, u.telephone AS agent_tel,
                      u.email AS agent_email, a.nom AS agence_nom, a.adresse AS agence_adresse,
                      a.ville AS agence_ville, a.telephone AS agence_tel
               FROM biens b
               LEFT JOIN utilisateurs u ON b.agent_id = u.id
               LEFT JOIN agences a ON b.agence_id = a.id
               WHERE b.id = ?""",
            (bien_id,)
        )
        bien = row_to_dict(cur.fetchone())
        if not bien:
            return jsonify({"erreur": "Bien introuvable"}), 404

        cur.execute("UPDATE biens SET vues = vues + 1 WHERE id = ?", (bien_id,))

        cur.execute("SELECT * FROM images_biens WHERE bien_id = ? ORDER BY est_principale DESC, ordre", (bien_id,))
        bien["images"] = rows_to_list(cur.fetchall())

        cur.execute(
            """SELECT b.id, b.titre, b.prix, b.surface, b.type_bien, b.ville, b.statut
               FROM biens b
               WHERE b.ville = ? AND b.id != ? AND b.statut = 'disponible'
               LIMIT 3""",
            (bien["ville"], bien_id)
        )
        similaires = rows_to_list(cur.fetchall())
        similaires = _attach_images(cur, similaires)
        bien["similaires"] = similaires

    return jsonify(bien), 200


@props_bp.post("/")
@jwt_required()
def creer_bien():
    claims = get_jwt()
    if claims.get("role") not in ROLES_AGENTS:
        return jsonify({"erreur": "Accès refusé"}), 403

    data = request.get_json(silent=True) or {}
    required = ["titre", "type_bien", "prix", "surface", "adresse", "ville", "code_postal"]
    if not all(data.get(f) for f in required):
        return jsonify({"erreur": "Champs obligatoires manquants"}), 400

    user_id = int(get_jwt_identity())

    with db_cursor() as cur:
        cur.execute(
            """INSERT INTO biens
               (titre, description, type_bien, type_transaction, statut, prix, surface,
                nb_pieces, nb_chambres, nb_salles_bain, etage, annee_construction,
                parking, jardin, balcon, cave, ascenseur, dpe,
                adresse, ville, code_postal, latitude, longitude,
                agence_id, agent_id, en_vedette)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                data["titre"], data.get("description"), data["type_bien"],
                data.get("transaction", "vente"), data.get("statut", "disponible"),
                float(data["prix"]), float(data["surface"]),
                data.get("nb_pieces"), data.get("nb_chambres"), data.get("nb_salles_bain"),
                data.get("etage"), data.get("annee_construction"),
                int(data.get("parking", 0)), int(data.get("jardin", 0)),
                int(data.get("balcon", 0)), int(data.get("cave", 0)),
                int(data.get("ascenseur", 0)), data.get("dpe"),
                data["adresse"], data["ville"], data["code_postal"],
                data.get("latitude"), data.get("longitude"),
                claims.get("agence_id"), user_id,
                int(data.get("en_vedette", 0))
            )
        )
        bien_id = cur.lastrowid

        images = data.get("images", [])
        for i, url in enumerate(images):
            cur.execute(
                "INSERT INTO images_biens (bien_id, url, est_principale, ordre) VALUES (?,?,?,?)",
                (bien_id, url, 1 if i == 0 else 0, i)
            )

    return jsonify({"id": bien_id, "message": "Bien créé avec succès"}), 201


@props_bp.put("/<int:bien_id>")
@jwt_required()
def modifier_bien(bien_id):
    claims = get_jwt()
    role = claims.get("role")
    user_id = int(get_jwt_identity())

    with db_cursor() as cur:
        cur.execute("SELECT * FROM biens WHERE id = ?", (bien_id,))
        bien = row_to_dict(cur.fetchone())
        if not bien:
            return jsonify({"erreur": "Bien introuvable"}), 404

        if role not in {"super_admin"} and bien["agent_id"] != user_id:
            return jsonify({"erreur": "Accès refusé"}), 403

        data = request.get_json(silent=True) or {}
        fields = ["titre", "description", "type_bien", "type_transaction", "statut", "prix", "surface",
                  "nb_pieces", "nb_chambres", "nb_salles_bain", "etage", "annee_construction",
                  "parking", "jardin", "balcon", "cave", "ascenseur", "dpe",
                  "adresse", "ville", "code_postal", "en_vedette"]
        updates = {f: data[f] for f in fields if f in data}
        if not updates:
            return jsonify({"erreur": "Aucune donnée à mettre à jour"}), 400

        set_clause = ", ".join(f"{k} = ?" for k in updates)
        cur.execute(
            f"UPDATE biens SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            list(updates.values()) + [bien_id]
        )

    return jsonify({"message": "Bien mis à jour"}), 200


@props_bp.delete("/<int:bien_id>")
@jwt_required()
def supprimer_bien(bien_id):
    claims = get_jwt()
    role = claims.get("role")
    user_id = int(get_jwt_identity())

    with db_cursor() as cur:
        cur.execute("SELECT agent_id FROM biens WHERE id = ?", (bien_id,))
        row = cur.fetchone()
        if not row:
            return jsonify({"erreur": "Bien introuvable"}), 404
        if role not in {"super_admin"} and row["agent_id"] != user_id:
            return jsonify({"erreur": "Accès refusé"}), 403
        cur.execute("DELETE FROM biens WHERE id = ?", (bien_id,))

    return jsonify({"message": "Bien supprimé"}), 200


# --- Favoris ---

@props_bp.post("/<int:bien_id>/favoris")
@jwt_required()
def ajouter_favori(bien_id):
    user_id = get_jwt_identity()
    with db_cursor() as cur:
        try:
            cur.execute("INSERT INTO favoris (client_id, bien_id) VALUES (?,?)", (user_id, bien_id))
        except Exception:
            return jsonify({"message": "Déjà en favoris"}), 200
    return jsonify({"message": "Ajouté aux favoris"}), 201


@props_bp.delete("/<int:bien_id>/favoris")
@jwt_required()
def supprimer_favori(bien_id):
    user_id = get_jwt_identity()
    with db_cursor() as cur:
        cur.execute("DELETE FROM favoris WHERE client_id = ? AND bien_id = ?", (user_id, bien_id))
    return jsonify({"message": "Retiré des favoris"}), 200


@props_bp.get("/favoris/mes")
@jwt_required()
def mes_favoris():
    user_id = get_jwt_identity()
    with db_cursor() as cur:
        cur.execute(
            """SELECT b.*, a.nom AS agence_nom
               FROM favoris f
               JOIN biens b ON f.bien_id = b.id
               LEFT JOIN agences a ON b.agence_id = a.id
               WHERE f.client_id = ?
               ORDER BY f.created_at DESC""",
            (user_id,)
        )
        biens = rows_to_list(cur.fetchall())
        biens = _attach_images(cur, biens)
    return jsonify(biens), 200


# --- Demandes ---

@props_bp.post("/<int:bien_id>/demandes")
def creer_demande(bien_id):
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"erreur": "Message requis"}), 400

    claims = _get_claims()
    client_id = int(get_jwt_identity()) if claims else None

    with db_cursor() as cur:
        cur.execute("SELECT agent_id FROM biens WHERE id = ?", (bien_id,))
        row = cur.fetchone()
        if not row:
            return jsonify({"erreur": "Bien introuvable"}), 404
        agent_id = row["agent_id"]

        cur.execute(
            """INSERT INTO demandes (bien_id, client_id, agent_id, nom_contact, email_contact, tel_contact, message)
               VALUES (?,?,?,?,?,?,?)""",
            (bien_id, client_id, agent_id,
             data.get("nom"), data.get("email"), data.get("telephone"), message)
        )
    return jsonify({"message": "Demande envoyée avec succès"}), 201


@props_bp.get("/demandes/mes")
@jwt_required()
def mes_demandes():
    user_id = get_jwt_identity()
    claims = get_jwt()
    role = claims.get("role")

    with db_cursor() as cur:
        if role in ROLES_AGENTS:
            cur.execute(
                """SELECT d.*, b.titre AS bien_titre, b.ville AS bien_ville
                   FROM demandes d JOIN biens b ON d.bien_id = b.id
                   WHERE d.agent_id = ? ORDER BY d.created_at DESC""",
                (user_id,)
            )
        else:
            cur.execute(
                """SELECT d.*, b.titre AS bien_titre, b.ville AS bien_ville
                   FROM demandes d JOIN biens b ON d.bien_id = b.id
                   WHERE d.client_id = ? ORDER BY d.created_at DESC""",
                (user_id,)
            )
        return jsonify(rows_to_list(cur.fetchall())), 200


# --- Offres ---

@props_bp.post("/<int:bien_id>/offres")
@jwt_required()
def creer_offre(bien_id):
    user_id = get_jwt_identity()
    data = request.get_json(silent=True) or {}
    montant = data.get("montant")
    if not montant:
        return jsonify({"erreur": "Montant requis"}), 400

    with db_cursor() as cur:
        cur.execute("SELECT id FROM biens WHERE id = ? AND statut = 'disponible'", (bien_id,))
        if not cur.fetchone():
            return jsonify({"erreur": "Bien indisponible"}), 400
        cur.execute(
            "INSERT INTO offres (bien_id, client_id, montant, message) VALUES (?,?,?,?)",
            (bien_id, user_id, float(montant), data.get("message"))
        )
    return jsonify({"message": "Offre soumise avec succès"}), 201


@props_bp.get("/offres/mes")
@jwt_required()
def mes_offres():
    user_id = get_jwt_identity()
    with db_cursor() as cur:
        cur.execute(
            """SELECT o.*, b.titre AS bien_titre, b.ville AS bien_ville, b.prix AS bien_prix
               FROM offres o JOIN biens b ON o.bien_id = b.id
               WHERE o.client_id = ? ORDER BY o.created_at DESC""",
            (user_id,)
        )
        return jsonify(rows_to_list(cur.fetchall())), 200
