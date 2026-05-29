-- ============================================================
-- YMMO - Schéma de base de données
-- Plateforme immobilière centralisée
-- ============================================================

PRAGMA foreign_keys = ON;

-- ------------------------------------------------------------
-- Table : agences
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS agences (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nom         TEXT NOT NULL,
    adresse     TEXT NOT NULL,
    ville       TEXT NOT NULL,
    code_postal TEXT NOT NULL,
    telephone   TEXT,
    email       TEXT,
    description TEXT,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Table : utilisateurs
-- role : 'super_admin' | 'admin_agence' | 'agent' | 'client'
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS utilisateurs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    email           TEXT    NOT NULL UNIQUE,
    mot_de_passe    TEXT    NOT NULL,
    role            TEXT    NOT NULL DEFAULT 'client',
    prenom          TEXT    NOT NULL,
    nom             TEXT    NOT NULL,
    telephone       TEXT,
    agence_id       INTEGER REFERENCES agences(id) ON DELETE SET NULL,
    actif           INTEGER NOT NULL DEFAULT 1,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Table : biens
-- type_bien  : 'appartement' | 'maison' | 'villa' | 'studio' |
--              'bureau' | 'local_commercial' | 'terrain' | 'immeuble'
-- type_transaction: 'vente' | 'location'
-- statut     : 'disponible' | 'offre_en_cours' | 'vendu' | 'loue'
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS biens (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    titre           TEXT    NOT NULL,
    description     TEXT,
    type_bien       TEXT    NOT NULL,
    type_transaction TEXT    NOT NULL DEFAULT 'vente',
    statut          TEXT    NOT NULL DEFAULT 'disponible',
    prix            REAL    NOT NULL,
    surface         REAL    NOT NULL,
    nb_pieces       INTEGER,
    nb_chambres     INTEGER,
    nb_salles_bain  INTEGER,
    etage           INTEGER,
    nb_etages       INTEGER,
    annee_construction INTEGER,
    parking         INTEGER DEFAULT 0,
    jardin          INTEGER DEFAULT 0,
    balcon          INTEGER DEFAULT 0,
    cave            INTEGER DEFAULT 0,
    ascenseur       INTEGER DEFAULT 0,
    dpe             TEXT,
    adresse         TEXT    NOT NULL,
    ville           TEXT    NOT NULL,
    code_postal     TEXT    NOT NULL,
    latitude        REAL,
    longitude       REAL,
    agence_id       INTEGER REFERENCES agences(id) ON DELETE SET NULL,
    agent_id        INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
    en_vedette      INTEGER DEFAULT 0,
    vues            INTEGER DEFAULT 0,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Table : images_biens
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS images_biens (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    bien_id     INTEGER NOT NULL REFERENCES biens(id) ON DELETE CASCADE,
    url         TEXT    NOT NULL,
    est_principale INTEGER DEFAULT 0,
    ordre       INTEGER DEFAULT 0
);

-- ------------------------------------------------------------
-- Table : demandes (inquiries / contact pour un bien)
-- statut : 'nouvelle' | 'en_cours' | 'traitee' | 'fermee'
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS demandes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    bien_id     INTEGER NOT NULL REFERENCES biens(id) ON DELETE CASCADE,
    client_id   INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
    agent_id    INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
    nom_contact TEXT,
    email_contact TEXT,
    tel_contact TEXT,
    message     TEXT    NOT NULL,
    statut      TEXT    NOT NULL DEFAULT 'nouvelle',
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Table : offres
-- statut : 'en_attente' | 'acceptee' | 'refusee' | 'expiree'
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS offres (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    bien_id     INTEGER NOT NULL REFERENCES biens(id) ON DELETE CASCADE,
    client_id   INTEGER NOT NULL REFERENCES utilisateurs(id) ON DELETE CASCADE,
    montant     REAL    NOT NULL,
    message     TEXT,
    statut      TEXT    NOT NULL DEFAULT 'en_attente',
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Table : favoris
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS favoris (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id   INTEGER NOT NULL REFERENCES utilisateurs(id) ON DELETE CASCADE,
    bien_id     INTEGER NOT NULL REFERENCES biens(id) ON DELETE CASCADE,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(client_id, bien_id)
);

-- ------------------------------------------------------------
-- Table : transactions (ventes finalisées)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS transactions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    bien_id         INTEGER NOT NULL REFERENCES biens(id),
    acheteur_id     INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
    agent_id        INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
    agence_id       INTEGER REFERENCES agences(id) ON DELETE SET NULL,
    prix_vente      REAL    NOT NULL,
    date_signature  DATE,
    type_transaction TEXT   NOT NULL DEFAULT 'vente',
    ville           TEXT,
    type_bien       TEXT,
    surface         REAL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Index pour les performances
-- ------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_biens_ville     ON biens(ville);
CREATE INDEX IF NOT EXISTS idx_biens_type      ON biens(type_bien);
CREATE INDEX IF NOT EXISTS idx_biens_statut    ON biens(statut);
CREATE INDEX IF NOT EXISTS idx_biens_prix      ON biens(prix);
CREATE INDEX IF NOT EXISTS idx_biens_agence    ON biens(agence_id);
CREATE INDEX IF NOT EXISTS idx_demandes_bien   ON demandes(bien_id);
CREATE INDEX IF NOT EXISTS idx_offres_bien     ON offres(bien_id);
CREATE INDEX IF NOT EXISTS idx_favoris_client  ON favoris(client_id);
CREATE INDEX IF NOT EXISTS idx_transactions_dt ON transactions(created_at);
