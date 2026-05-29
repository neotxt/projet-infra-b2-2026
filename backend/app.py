"""
YMMO - API Flask
Point d'entrée principal de l'application backend.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import Config
from routes.auth import auth_bp
from routes.properties import props_bp
from routes.agencies import agencies_bp
from routes.analytics import analytics_bp
from routes.admin import admin_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["JWT_SECRET_KEY"] = Config.JWT_SECRET_KEY
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = Config.JWT_ACCESS_TOKEN_EXPIRES

    CORS(app, resources={r"/api/*": {"origins": Config.CORS_ORIGINS}})
    JWTManager(app)

    for bp in (auth_bp, props_bp, agencies_bp, analytics_bp, admin_bp):
        app.register_blueprint(bp)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "version": "1.0.0"}), 200

    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"erreur": "Ressource introuvable"}), 404

    @app.errorhandler(405)
    def method_not_allowed(_):
        return jsonify({"erreur": "Méthode non autorisée"}), 405

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"erreur": "Erreur interne du serveur", "detail": str(e)}), 500

    return app


if __name__ == "__main__":
    from init_db import init_database
    init_database()
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=Config.DEBUG)
