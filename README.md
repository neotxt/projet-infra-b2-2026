# Ymmo – Plateforme Immobilière

Projet UF B2 INFRA & DEV – Ynov Informatique  
Plateforme web centralisée pour la gestion de l'achat et de la vente de biens immobiliers.

---

## Structure du projet

```
projet-infra-b2-2026/
├── index.html               # Page d'accueil
├── acheter.html             # Recherche de biens
├── bien.html                # Détail d'un bien
├── vendre.html              # Vente / Estimation
├── agences.html             # Nos 12 agences
├── contact.html             # Formulaire de contact
├── connexion.html           # Authentification
├── inscription.html         # Création de compte
├── dashboard-client.html    # Espace client
├── dashboard-agent.html     # Espace agent commercial
├── dashboard-admin.html     # Espace administrateur
├── analytique.html          # Tableau de bord analytique
├── assets/
│   ├── css/
│   │   ├── style.css        # Styles globaux + responsive
│   │   └── dashboard.css    # Styles dashboards
│   └── js/
│       ├── api.js           # Client API REST
│       ├── auth.js          # Authentification + utilitaires
│       ├── main.js          # Page d'accueil
│       ├── properties.js    # Listing et détail des biens
│       └── dashboard.js     # Logique des tableaux de bord
├── backend/
│   ├── app.py               # Entrée Flask (API REST)
│   ├── config.py            # Configuration
│   ├── database.py          # Connexion SQLite
│   ├── init_db.py           # Initialisation de la base
│   ├── requirements.txt     # Dépendances Python
│   └── routes/
│       ├── auth.py          # /api/auth/*
│       ├── properties.py    # /api/biens/*
│       ├── agencies.py      # /api/agences/*
│       ├── analytics.py     # /api/analytique/*
│       └── admin.py         # /api/admin/*
├── database/
│   ├── schema.sql           # Schéma de base de données
│   └── seed.sql             # Données de démonstration
└── data/
    └── analysis.py          # Analyse de données Python (pandas/sklearn)
```

---

## Stack technique

| Couche       | Technologie                          |
|--------------|--------------------------------------|
| Frontend     | HTML5, CSS3, JavaScript (Vanilla)    |
| Backend      | Python 3.11+, Flask 3.0             |
| Base de données | SQLite (via module sqlite3)       |
| Auth         | JWT (flask-jwt-extended)            |
| Data Science | pandas, numpy, matplotlib, scikit-learn |
| Charts       | Chart.js 4 (CDN)                    |

---

## Installation et démarrage

### Prérequis
- Python 3.11 ou supérieur
- Un serveur statique local (Live Server VS Code, ou Python http.server)

### 1. Installer les dépendances Python

```bash
cd backend
pip install -r requirements.txt
```

### 2. Initialiser la base de données

```bash
cd backend
python init_db.py
```

Cela crée `database/ymmo.db` avec le schéma et les données de démonstration.

### 3. Démarrer le backend Flask

```bash
cd backend
python app.py
```

L'API est accessible sur : **http://localhost:5000**

### 4. Servir le frontend

Avec VS Code Live Server (recommandé) ou :

```bash
# Depuis la racine du projet
python -m http.server 5500
```

Accès : **http://localhost:5500**

---

## Comptes de démonstration

> Mot de passe universel : **`Ymmo2024!`**

| Rôle         | Email                        | Accès                              |
|--------------|------------------------------|------------------------------------|
| Super Admin  | admin@ymmo.fr                | Tout (analytics, admin, biens…)   |
| Admin Agence | marie.martin@ymmo.fr         | Gestion agence + biens + users     |
| Agent        | pierre.durand@ymmo.fr        | Gestion de ses biens + demandes    |
| Client       | client1@mail.com             | Favoris, demandes, offres          |

---

## Endpoints API principaux

| Méthode | Route                         | Description                        |
|---------|-------------------------------|------------------------------------|
| POST    | /api/auth/connexion           | Connexion (retourne JWT)           |
| POST    | /api/auth/inscription         | Inscription client                 |
| GET     | /api/biens/                   | Liste des biens (avec filtres)     |
| GET     | /api/biens/:id                | Détail d'un bien                   |
| POST    | /api/biens/                   | Créer un bien (agent requis)       |
| POST    | /api/biens/:id/demandes       | Envoyer une demande de contact     |
| POST    | /api/biens/:id/offres         | Soumettre une offre d'achat        |
| GET     | /api/agences/                 | Liste des agences                  |
| GET     | /api/analytique/resume        | KPIs principaux (admin)            |
| GET     | /api/analytique/ventes-par-mois | Ventes mensuelles (admin)       |
| GET     | /api/analytique/par-type      | Stats par type de bien (admin)     |
| GET     | /api/analytique/biens-populaires | Top biens (agent+)             |

---

## Matrice des droits

| Fonctionnalité          | Client | Agent | Admin Agence | Super Admin |
|-------------------------|--------|-------|--------------|-------------|
| Consulter les biens     | ✅     | ✅    | ✅           | ✅          |
| Créer un bien           | ❌     | ✅    | ✅           | ✅          |
| Modifier/supprimer bien | ❌     | ✅*   | ✅           | ✅          |
| Envoyer une demande     | ✅     | ✅    | ✅           | ✅          |
| Soumettre une offre     | ✅     | ❌    | ❌           | ✅          |
| Gérer les demandes      | ❌     | ✅    | ✅           | ✅          |
| Gérer les offres        | ❌     | ❌    | ✅           | ✅          |
| Gérer les utilisateurs  | ❌     | ❌    | ✅           | ✅          |
| Voir les analytics      | ❌     | ✅†  | ✅           | ✅          |
| Gérer les agences       | ❌     | ❌    | ✅           | ✅          |

*Agent : uniquement ses propres biens  
†Agent : KPIs de son activité uniquement

---

## Analyse de données

Générer les rapports statistiques :

```bash
cd data
python analysis.py
```

Rapports générés dans `data/reports/` :
- `ventes_mensuelles.png` – Volume et CA par mois
- `par_type.png` – Répartition et prix m² par type de bien
- `par_ville.png` – Performances par ville
- `prevision_prix.png` – Prévision des prix (régression linéaire)
- `statistiques.png` – Distribution et boîtes à moustaches
- `rapport.json` – Données complètes en JSON

---

## Fonctionnalités principales

### Côté client (public)
- Recherche avancée avec filtres (ville, type, budget, surface, pièces)
- Galerie photos et détail complet des biens
- Envoi de demande de contact sans compte
- Inscription / Connexion sécurisée (JWT)
- Gestion des favoris
- Soumission d'offres d'achat

### Côté professionnel
- **Agent** : publication et gestion de ses biens, suivi des demandes clients
- **Admin Agence** : gestion complète de l'agence, biens et équipe
- **Super Admin** : vue globale, analytics, gestion de tous les utilisateurs

### Analytics
- Dashboard avec Chart.js (histogrammes, courbes, camembert, barres)
- Évolution mensuelle des ventes et du CA
- Répartition par type de bien
- Top villes par transactions
- Prix moyen au m² par type
- Tendance et prévision des prix (régression linéaire Python)
- Biens les plus populaires (scoring vues + favoris + demandes)

---

## Principes de développement appliqués

- **SOLID** : séparation routes / database / config
- **DRY** : helpers partagés (Fmt, Auth, Toast, buildCardBien)
- **KISS** : SQLite natif, Vanilla JS sans framework lourd
- **Responsive** : mobile-first avec CSS Grid/Flexbox
- **Sécurité** : JWT, hash bcrypt, CORS, foreign keys SQLite
- **Accessibilité** : balises sémantiques, aria-label, contrastes WCAG AA

---

*Projet réalisé dans le cadre du Bachelor 2 Ynov Informatique – 2025/2026*
