"""
YMMO - Analyse et prévisions du marché immobilier
Utilise pandas, matplotlib, numpy et scikit-learn pour produire des rapports.
"""
import sqlite3
import os
import json
from datetime import datetime

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from sklearn.linear_model import LinearRegression

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "ymmo.db")
REPORTS_DIR = os.path.join(os.path.dirname(__file__), "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

PALETTE = ["#0f2c4a", "#c9932a", "#1a4a7a", "#e8b345", "#2d6a9f", "#f0c060"]
sns.set_theme(style="whitegrid", palette=PALETTE)


# -----------------------------------------------------------
# Chargement des données
# -----------------------------------------------------------

def _load(query: str, params=()) -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def load_transactions() -> pd.DataFrame:
    df = _load(
        """SELECT t.*, b.nb_pieces, b.nb_chambres
           FROM transactions t LEFT JOIN biens b ON t.bien_id = b.id
           WHERE t.date_signature IS NOT NULL"""
    )
    df["date_signature"] = pd.to_datetime(df["date_signature"])
    df["annee"] = df["date_signature"].dt.year
    df["mois"] = df["date_signature"].dt.month
    df["trimestre"] = df["date_signature"].dt.quarter
    df["prix_m2"] = df["prix_vente"] / df["surface"].replace(0, np.nan)
    return df


def load_biens() -> pd.DataFrame:
    return _load("SELECT * FROM biens")


# -----------------------------------------------------------
# 1. Évolution mensuelle des ventes
# -----------------------------------------------------------

def rapport_ventes_mensuelles(df: pd.DataFrame) -> dict:
    mensuel = (
        df.groupby(["annee", "mois"])
        .agg(nb_ventes=("id", "count"), ca=("prix_vente", "sum"), prix_moyen=("prix_vente", "mean"))
        .reset_index()
    )
    mensuel["periode"] = pd.to_datetime(mensuel[["annee", "mois"]].assign(day=1))

    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    fig.suptitle("Évolution mensuelle des ventes Ymmo", fontsize=16, fontweight="bold", color="#0f2c4a")

    axes[0].bar(mensuel["periode"], mensuel["nb_ventes"], color="#0f2c4a", width=20)
    axes[0].set_ylabel("Nombre de ventes")
    axes[0].set_title("Volume de ventes")

    axes[1].plot(mensuel["periode"], mensuel["ca"] / 1e6, marker="o", color="#c9932a", linewidth=2)
    axes[1].set_ylabel("CA (M€)")
    axes[1].set_title("Chiffre d'affaires")
    axes[1].yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1fM€"))

    plt.tight_layout()
    path = os.path.join(REPORTS_DIR, "ventes_mensuelles.png")
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()

    return {
        "rapport": "Ventes mensuelles",
        "graphique": path,
        "donnees": mensuel.to_dict(orient="records")
    }


# -----------------------------------------------------------
# 2. Répartition par type de bien
# -----------------------------------------------------------

def rapport_par_type(df: pd.DataFrame) -> dict:
    par_type = (
        df.groupby("type_bien")
        .agg(nb=("id", "count"), prix_moyen=("prix_vente", "mean"), prix_m2_moyen=("prix_m2", "mean"))
        .reset_index()
        .sort_values("nb", ascending=False)
    )

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle("Analyse par type de bien", fontsize=16, fontweight="bold", color="#0f2c4a")

    wedges, texts, autotexts = axes[0].pie(
        par_type["nb"], labels=par_type["type_bien"],
        autopct="%1.1f%%", colors=PALETTE, startangle=140
    )
    axes[0].set_title("Répartition des transactions")

    bars = axes[1].bar(par_type["type_bien"], par_type["prix_m2_moyen"], color=PALETTE[:len(par_type)])
    axes[1].set_title("Prix moyen au m²")
    axes[1].set_ylabel("€/m²")
    axes[1].set_xticklabels(par_type["type_bien"], rotation=35, ha="right")
    for bar, val in zip(bars, par_type["prix_m2_moyen"]):
        if not np.isnan(val):
            axes[1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 50,
                         f"{val:,.0f}€", ha="center", fontsize=8, color="#0f2c4a")

    plt.tight_layout()
    path = os.path.join(REPORTS_DIR, "par_type.png")
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()

    return {
        "rapport": "Analyse par type de bien",
        "graphique": path,
        "donnees": par_type.to_dict(orient="records")
    }


# -----------------------------------------------------------
# 3. Carte thermique prix par ville
# -----------------------------------------------------------

def rapport_par_ville(df: pd.DataFrame) -> dict:
    par_ville = (
        df.groupby("ville")
        .agg(nb=("id", "count"), ca=("prix_vente", "sum"), prix_moyen=("prix_vente", "mean"), prix_m2=("prix_m2", "mean"))
        .reset_index()
        .sort_values("nb", ascending=False)
        .head(12)
    )

    fig, ax = plt.subplots(figsize=(12, 6))
    fig.suptitle("Performance par ville", fontsize=16, fontweight="bold", color="#0f2c4a")

    colors = [PALETTE[0] if i < 3 else PALETTE[1] for i in range(len(par_ville))]
    bars = ax.barh(par_ville["ville"], par_ville["nb"], color=colors)
    ax.set_xlabel("Nombre de transactions")
    ax.invert_yaxis()

    ax2 = ax.twiny()
    ax2.plot(par_ville["prix_moyen"], par_ville["ville"], "D--", color="#c9932a", markersize=8)
    ax2.set_xlabel("Prix moyen (€)", color="#c9932a")
    ax2.tick_params(axis="x", labelcolor="#c9932a")

    plt.tight_layout()
    path = os.path.join(REPORTS_DIR, "par_ville.png")
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()

    return {
        "rapport": "Performance par ville",
        "graphique": path,
        "donnees": par_ville.to_dict(orient="records")
    }


# -----------------------------------------------------------
# 4. Prévision des prix (régression linéaire)
# -----------------------------------------------------------

def rapport_prevision_prix(df: pd.DataFrame) -> dict:
    mensuel = (
        df.groupby(["annee", "mois"])["prix_vente"].mean().reset_index()
    )
    mensuel["t"] = np.arange(len(mensuel))

    X = mensuel[["t"]].values
    y = mensuel["prix_vente"].values

    model = LinearRegression()
    model.fit(X, y)

    n_fut = 6
    t_fut = np.arange(len(mensuel), len(mensuel) + n_fut).reshape(-1, 1)
    y_pred_hist = model.predict(X)
    y_pred_fut = model.predict(t_fut)

    last_date = datetime(int(mensuel["annee"].iloc[-1]), int(mensuel["mois"].iloc[-1]), 1)
    dates_hist = pd.date_range(
        start=datetime(int(mensuel["annee"].iloc[0]), int(mensuel["mois"].iloc[0]), 1),
        periods=len(mensuel), freq="MS"
    )
    dates_fut = pd.date_range(start=last_date, periods=n_fut + 1, freq="MS")[1:]

    fig, ax = plt.subplots(figsize=(12, 6))
    fig.suptitle("Prévision des prix de vente – 6 prochains mois", fontsize=16, fontweight="bold", color="#0f2c4a")

    ax.plot(dates_hist, y / 1000, "o-", color="#0f2c4a", label="Prix réel (k€)", linewidth=2)
    ax.plot(dates_hist, y_pred_hist / 1000, "--", color="#1a4a7a", alpha=0.6, label="Tendance")
    ax.plot(dates_fut, y_pred_fut / 1000, "s--", color="#c9932a", label="Prévision (k€)", linewidth=2)
    ax.fill_between(dates_fut,
                    (y_pred_fut * 0.92) / 1000,
                    (y_pred_fut * 1.08) / 1000,
                    alpha=0.15, color="#c9932a", label="Intervalle ±8%")
    ax.set_ylabel("Prix moyen (k€)")
    ax.legend()
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}k€"))

    plt.tight_layout()
    path = os.path.join(REPORTS_DIR, "prevision_prix.png")
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()

    evolution = ((y_pred_fut[-1] - y[-1]) / y[-1]) * 100

    return {
        "rapport": "Prévision des prix",
        "graphique": path,
        "evolution_prevue_pct": round(evolution, 2),
        "prix_actuel_moyen": round(float(y[-1]), 0),
        "prix_prevu_moyen": round(float(y_pred_fut[-1]), 0)
    }


# -----------------------------------------------------------
# 5. Statistiques descriptives
# -----------------------------------------------------------

def rapport_statistiques(df: pd.DataFrame) -> dict:
    stats = {
        "prix_moyen": round(df["prix_vente"].mean(), 0),
        "prix_median": round(df["prix_vente"].median(), 0),
        "prix_min": round(df["prix_vente"].min(), 0),
        "prix_max": round(df["prix_vente"].max(), 0),
        "surface_moyenne": round(df["surface"].mean(), 1),
        "prix_m2_moyen": round(df["prix_m2"].mean(), 0),
        "nb_transactions": len(df),
        "ca_total": round(df["prix_vente"].sum(), 0),
        "type_bien_populaire": df["type_bien"].value_counts().idxmax(),
        "ville_active": df["ville"].value_counts().idxmax()
    }

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("Distribution des prix – Marché Ymmo", fontsize=16, fontweight="bold", color="#0f2c4a")

    ventes = df[df["type_transaction"] == "vente"]["prix_vente"]
    axes[0].hist(ventes / 1000, bins=15, color="#0f2c4a", edgecolor="white", alpha=0.85)
    axes[0].axvline(ventes.mean() / 1000, color="#c9932a", linestyle="--", linewidth=2, label=f"Moyenne: {ventes.mean()/1000:.0f}k€")
    axes[0].axvline(ventes.median() / 1000, color="#e8b345", linestyle="-.", linewidth=2, label=f"Médiane: {ventes.median()/1000:.0f}k€")
    axes[0].set_xlabel("Prix (k€)")
    axes[0].set_ylabel("Fréquence")
    axes[0].set_title("Distribution des prix de vente")
    axes[0].legend()

    axes[1].boxplot(
        [df[df["type_bien"] == t]["prix_vente"].dropna() / 1000
         for t in df["type_bien"].unique() if len(df[df["type_bien"] == t]) > 0],
        labels=df["type_bien"].unique(),
        patch_artist=True,
        boxprops=dict(facecolor="#0f2c4a", alpha=0.7),
        medianprops=dict(color="#c9932a", linewidth=2)
    )
    axes[1].set_title("Boîtes à moustaches par type")
    axes[1].set_ylabel("Prix (k€)")
    axes[1].set_xticklabels(df["type_bien"].unique(), rotation=30, ha="right")

    plt.tight_layout()
    path = os.path.join(REPORTS_DIR, "statistiques.png")
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()

    return {"rapport": "Statistiques descriptives", "graphique": path, "stats": stats}


# -----------------------------------------------------------
# Rapport complet
# -----------------------------------------------------------

def generer_rapport_complet() -> str:
    print("Chargement des données...")
    df = load_transactions()
    if df.empty:
        print("Aucune transaction trouvée.")
        return ""

    print(f"{len(df)} transactions chargées.")
    resultats = {}

    print("1/5 Ventes mensuelles...")
    resultats["ventes_mensuelles"] = rapport_ventes_mensuelles(df)

    print("2/5 Par type de bien...")
    resultats["par_type"] = rapport_par_type(df)

    print("3/5 Par ville...")
    resultats["par_ville"] = rapport_par_ville(df)

    print("4/5 Prévision des prix...")
    resultats["prevision"] = rapport_prevision_prix(df)

    print("5/5 Statistiques...")
    resultats["statistiques"] = rapport_statistiques(df)

    rapport_path = os.path.join(REPORTS_DIR, "rapport.json")
    with open(rapport_path, "w", encoding="utf-8") as f:
        safe = {
            k: {kk: (vv if not hasattr(vv, "tolist") else vv.tolist()) for kk, vv in v.items()}
            for k, v in resultats.items()
        }
        json.dump(safe, f, ensure_ascii=False, indent=2, default=str)

    print(f"\nRapport sauvegardé : {rapport_path}")
    print(f"Graphiques dans : {REPORTS_DIR}")
    return rapport_path


if __name__ == "__main__":
    generer_rapport_complet()
