import os
from datetime import timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "ymmo-secret-key-change-in-production")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "ymmo-jwt-secret-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    DATABASE_PATH = os.path.join(BASE_DIR, "..", "database", "ymmo.db")
    SCHEMA_PATH = os.path.join(BASE_DIR, "..", "database", "schema.sql")
    SEED_PATH = os.path.join(BASE_DIR, "..", "database", "seed.sql")
    DEBUG = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    CORS_ORIGINS = "*"
