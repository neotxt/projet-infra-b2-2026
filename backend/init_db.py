"""Initialise la base de données SQLite avec le schéma et les données de démonstration."""
import sqlite3
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from config import Config


def init_database(force: bool = False):
    db_path = Config.DATABASE_PATH
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    if os.path.exists(db_path) and not force:
        print(f"Base de données existante : {db_path}")
        print("Utilisez --force pour réinitialiser.")
        return

    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")

    with open(Config.SCHEMA_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    print("Schéma créé.")

    with open(Config.SEED_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    print("Données de démonstration insérées.")

    conn.commit()
    conn.close()
    print(f"Base de données initialisée : {db_path}")
    print("\nComptes de démonstration (mot de passe : Ymmo2024!) :")
    print("  Super Admin  : admin@ymmo.fr")
    print("  Admin agence : marie.martin@ymmo.fr")
    print("  Agent        : pierre.durand@ymmo.fr")
    print("  Client       : client1@mail.com")


if __name__ == "__main__":
    force = "--force" in sys.argv
    init_database(force)
