from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token,
    jwt_required, get_jwt_identity, get_jwt
)
from werkzeug.security import generate_password_hash, check_password_hash
from database import db_cursor, row_to_dict

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

ROLES_AUTORISES = {"super_admin", "admin_agence", "agent", "client"}


@auth_bp.post("/connexion")
def connexion():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    mdp = data.get("mot_de_passe") or ""

    if not email or not mdp:
        return jsonify({"erreur": "Email et mot de passe requis"}), 400

    with db_cursor() as cur:
        cur.execute("SELECT * FROM utilisateurs WHERE email = ? AND actif = 1", (email,))
        user = row_to_dict(cur.fetchone())

    if not user or not check_password_hash(user["mot_de_passe"], mdp):
        return jsonify({"erreur": "Identifiants incorrects"}), 401

    identity = str(user["id"])
    additional = {"role": user["role"], "agence_id": user["agence_id"]}
    access_token = create_access_token(identity=identity, additional_claims=additional)
    refresh_token = create_refresh_token(identity=identity, additional_claims=additional)

    user.pop("mot_de_passe", None)
    return jsonify({"access_token": access_token, "refresh_token": refresh_token, "utilisateur": user}), 200


@auth_bp.post("/inscription")
def inscription():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    mdp = data.get("mot_de_passe") or ""
    prenom = (data.get("prenom") or "").strip()
    nom = (data.get("nom") or "").strip()
    telephone = (data.get("telephone") or "").strip()

    if not all([email, mdp, prenom, nom]):
        return jsonify({"erreur": "Champs obligatoires manquants"}), 400
    if len(mdp) < 8:
        return jsonify({"erreur": "Le mot de passe doit contenir au moins 8 caractères"}), 400

    hash_mdp = generate_password_hash(mdp)

    with db_cursor() as cur:
        cur.execute("SELECT id FROM utilisateurs WHERE email = ?", (email,))
        if cur.fetchone():
            return jsonify({"erreur": "Cet email est déjà utilisé"}), 409
        cur.execute(
            "INSERT INTO utilisateurs (email, mot_de_passe, role, prenom, nom, telephone) VALUES (?,?,?,?,?,?)",
            (email, hash_mdp, "client", prenom, nom, telephone)
        )
        user_id = cur.lastrowid

    identity = str(user_id)
    additional = {"role": "client", "agence_id": None}
    access_token = create_access_token(identity=identity, additional_claims=additional)
    refresh_token = create_refresh_token(identity=identity, additional_claims=additional)
    return jsonify({"access_token": access_token, "refresh_token": refresh_token,
                    "utilisateur": {"id": user_id, "email": email, "prenom": prenom,
                                    "nom": nom, "role": "client"}}), 201


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    claims = get_jwt()
    additional = {"role": claims.get("role"), "agence_id": claims.get("agence_id")}
    return jsonify({"access_token": create_access_token(identity=identity, additional_claims=additional)}), 200


@auth_bp.get("/me")
@jwt_required()
def me():
    user_id = get_jwt_identity()
    with db_cursor() as cur:
        cur.execute(
            "SELECT id, email, role, prenom, nom, telephone, agence_id, created_at FROM utilisateurs WHERE id = ?",
            (user_id,)
        )
        user = row_to_dict(cur.fetchone())
    if not user:
        return jsonify({"erreur": "Utilisateur introuvable"}), 404
    return jsonify(user), 200


@auth_bp.put("/profil")
@jwt_required()
def modifier_profil():
    user_id = get_jwt_identity()
    data = request.get_json(silent=True) or {}
    prenom = (data.get("prenom") or "").strip()
    nom = (data.get("nom") or "").strip()
    telephone = (data.get("telephone") or "").strip()

    with db_cursor() as cur:
        cur.execute(
            "UPDATE utilisateurs SET prenom=?, nom=?, telephone=? WHERE id=?",
            (prenom, nom, telephone, user_id)
        )
    return jsonify({"message": "Profil mis à jour"}), 200
