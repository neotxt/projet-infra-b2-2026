from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt
from database import db_cursor, rows_to_list

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytique")

ROLES_ADMIN = {"super_admin", "admin_agence"}


@analytics_bp.get("/resume")
@jwt_required()
def resume():
    claims = get_jwt()
    if claims.get("role") not in {"super_admin", "admin_agence", "agent"}:
        return jsonify({"erreur": "Accès refusé"}), 403

    with db_cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM biens WHERE statut = 'disponible'")
        biens_dispo = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM biens WHERE statut = 'vendu'")
        biens_vendus = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM utilisateurs WHERE role = 'client'")
        nb_clients = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM demandes WHERE statut = 'nouvelle'")
        nouvelles_demandes = cur.fetchone()[0]
        cur.execute("SELECT COALESCE(SUM(prix_vente), 0) FROM transactions WHERE strftime('%Y', created_at) = strftime('%Y', 'now')")
        ca_annee = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM transactions WHERE strftime('%Y', created_at) = strftime('%Y', 'now')")
        ventes_annee = cur.fetchone()[0]

    return jsonify({
        "biens_disponibles": biens_dispo,
        "biens_vendus": biens_vendus,
        "nb_clients": nb_clients,
        "nouvelles_demandes": nouvelles_demandes,
        "chiffre_affaires_annee": ca_annee,
        "ventes_annee": ventes_annee
    }), 200


@analytics_bp.get("/ventes-par-mois")
@jwt_required()
def ventes_par_mois():
    claims = get_jwt()
    if claims.get("role") not in ROLES_ADMIN:
        return jsonify({"erreur": "Accès refusé"}), 403

    annee = request.args.get("annee", "2024")
    with db_cursor() as cur:
        cur.execute(
            """SELECT strftime('%m', date_signature) AS mois,
                      COUNT(*) AS nb_ventes,
                      SUM(prix_vente) AS ca,
                      AVG(prix_vente) AS prix_moyen
               FROM transactions
               WHERE strftime('%Y', date_signature) = ?
               GROUP BY mois ORDER BY mois""",
            (annee,)
        )
        data = rows_to_list(cur.fetchall())

    mois_labels = ["Jan","Fév","Mar","Avr","Mai","Jun","Jul","Aoû","Sep","Oct","Nov","Déc"]
    result = []
    for i in range(1, 13):
        m = str(i).zfill(2)
        row = next((r for r in data if r["mois"] == m), None)
        result.append({
            "mois": mois_labels[i - 1],
            "nb_ventes": row["nb_ventes"] if row else 0,
            "ca": round(row["ca"], 2) if row and row["ca"] else 0,
            "prix_moyen": round(row["prix_moyen"], 0) if row and row["prix_moyen"] else 0
        })
    return jsonify(result), 200


@analytics_bp.get("/par-type")
@jwt_required()
def par_type():
    claims = get_jwt()
    if claims.get("role") not in ROLES_ADMIN:
        return jsonify({"erreur": "Accès refusé"}), 403

    with db_cursor() as cur:
        cur.execute(
            """SELECT type_bien, COUNT(*) AS nb, AVG(prix_vente) AS prix_moyen
               FROM transactions GROUP BY type_bien ORDER BY nb DESC"""
        )
        return jsonify(rows_to_list(cur.fetchall())), 200


@analytics_bp.get("/par-ville")
@jwt_required()
def par_ville():
    claims = get_jwt()
    if claims.get("role") not in ROLES_ADMIN:
        return jsonify({"erreur": "Accès refusé"}), 403

    with db_cursor() as cur:
        cur.execute(
            """SELECT ville, COUNT(*) AS nb_transactions, SUM(prix_vente) AS ca_total,
                      AVG(prix_vente) AS prix_moyen, AVG(prix_vente / NULLIF(surface, 0)) AS prix_m2
               FROM transactions
               GROUP BY ville ORDER BY nb_transactions DESC LIMIT 12"""
        )
        return jsonify(rows_to_list(cur.fetchall())), 200


@analytics_bp.get("/prix-m2")
@jwt_required()
def prix_m2():
    claims = get_jwt()
    if claims.get("role") not in ROLES_ADMIN:
        return jsonify({"erreur": "Accès refusé"}), 403

    with db_cursor() as cur:
        cur.execute(
            """SELECT type_bien,
                      ROUND(AVG(prix_vente / NULLIF(surface, 0)), 0) AS prix_m2_moyen,
                      MIN(prix_vente / NULLIF(surface, 0)) AS prix_m2_min,
                      MAX(prix_vente / NULLIF(surface, 0)) AS prix_m2_max,
                      COUNT(*) AS nb
               FROM transactions
               WHERE surface IS NOT NULL AND surface > 0
               GROUP BY type_bien ORDER BY prix_m2_moyen DESC"""
        )
        return jsonify(rows_to_list(cur.fetchall())), 200


@analytics_bp.get("/tendance-prix")
@jwt_required()
def tendance_prix():
    claims = get_jwt()
    if claims.get("role") not in ROLES_ADMIN:
        return jsonify({"erreur": "Accès refusé"}), 403

    with db_cursor() as cur:
        cur.execute(
            """SELECT strftime('%Y-%m', date_signature) AS periode,
                      AVG(prix_vente) AS prix_moyen,
                      COUNT(*) AS nb
               FROM transactions
               WHERE date_signature IS NOT NULL
               GROUP BY periode ORDER BY periode"""
        )
        data = rows_to_list(cur.fetchall())

    if len(data) >= 2:
        for i in range(1, len(data)):
            prev = data[i-1]["prix_moyen"] or 1
            curr = data[i]["prix_moyen"] or 0
            data[i]["evolution_pct"] = round((curr - prev) / prev * 100, 2)
        data[0]["evolution_pct"] = 0.0

    return jsonify(data), 200


@analytics_bp.get("/biens-populaires")
@jwt_required()
def biens_populaires():
    claims = get_jwt()
    if claims.get("role") not in {"super_admin", "admin_agence", "agent"}:
        return jsonify({"erreur": "Accès refusé"}), 403

    with db_cursor() as cur:
        cur.execute(
            """SELECT b.id, b.titre, b.ville, b.prix, b.type_bien, b.vues,
                      COUNT(f.id) AS nb_favoris,
                      COUNT(d.id) AS nb_demandes,
                      (SELECT url FROM images_biens WHERE bien_id = b.id AND est_principale = 1 LIMIT 1) AS image
               FROM biens b
               LEFT JOIN favoris f ON f.bien_id = b.id
               LEFT JOIN demandes d ON d.bien_id = b.id
               GROUP BY b.id
               ORDER BY (b.vues + COUNT(f.id)*3 + COUNT(d.id)*5) DESC
               LIMIT 10"""
        )
        return jsonify(rows_to_list(cur.fetchall())), 200


@analytics_bp.get("/dashboard-agent")
@jwt_required()
def dashboard_agent():
    from flask_jwt_extended import get_jwt_identity
    user_id = int(get_jwt_identity())
    claims = get_jwt()
    if claims.get("role") not in {"super_admin", "admin_agence", "agent"}:
        return jsonify({"erreur": "Accès refusé"}), 403

    with db_cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM biens WHERE agent_id = ? AND statut = 'disponible'", (user_id,))
        mes_biens = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM biens WHERE agent_id = ? AND statut = 'vendu'", (user_id,))
        biens_vendus = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM demandes WHERE agent_id = ? AND statut = 'nouvelle'", (user_id,))
        nouvelles_demandes = cur.fetchone()[0]
        cur.execute(
            """SELECT b.id, b.titre, b.ville, b.prix, b.type_bien, b.vues, b.statut,
                      (SELECT url FROM images_biens WHERE bien_id = b.id AND est_principale = 1 LIMIT 1) AS image
               FROM biens b WHERE b.agent_id = ? ORDER BY b.created_at DESC LIMIT 5""",
            (user_id,)
        )
        derniers_biens = rows_to_list(cur.fetchall())
        cur.execute(
            """SELECT d.*, b.titre AS bien_titre FROM demandes d
               JOIN biens b ON d.bien_id = b.id
               WHERE d.agent_id = ? ORDER BY d.created_at DESC LIMIT 5""",
            (user_id,)
        )
        dernieres_demandes = rows_to_list(cur.fetchall())

    return jsonify({
        "mes_biens": mes_biens,
        "biens_vendus": biens_vendus,
        "nouvelles_demandes": nouvelles_demandes,
        "derniers_biens": derniers_biens,
        "dernieres_demandes": dernieres_demandes
    }), 200
