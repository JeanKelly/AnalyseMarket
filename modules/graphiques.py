# =============================================================
# MODULE  : graphiques.py
# AUTEUR  : Jean-Kelly & Lovecanne
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 1.0 — Graphiques Matplotlib
# =============================================================

import matplotlib.pyplot as plt
import pandas as pd

import os

# Créye dossier outputs si li pa egziste
os.makedirs("outputs", exist_ok=True)


# ----------------------------------------------------------
# PARTIE JEAN-KELLY
# ----------------------------------------------------------

def graphique_barres(produits_df):
    """
    Graphique en barres : revenu total par produit.

    Paramètre:
        produits_df (DataFrame) : résultat de ajouter_parts()
    """
    plt.figure(figsize=(8, 5))
    plt.bar(
        produits_df["produit"],
        produits_df["revenu_total"],
        color="steelblue",
        edgecolor="white",
        linewidth=0.8
    )
    plt.title("Revenu total par produit",
              fontsize=14, fontweight="bold")
    plt.xlabel("Produit")
    plt.ylabel("Revenu (HTG)")
    plt.tight_layout()
    plt.savefig("outputs/barres_produits.png", dpi=150)
    plt.close()
    print("  ✔ Graphique barres sauvegardé : outputs/barres_produits.png")


def graphique_camembert(produits_df):
    """
    Graphique camembert : parts de marché par produit.

    Paramètre:
        produits_df (DataFrame) : résultat de ajouter_parts()
    """
    plt.figure(figsize=(6, 6))
    plt.pie(
        produits_df["revenu_total"],
        labels=produits_df["produit"],
        autopct="%1.1f%%",
        startangle=140,
        colors=["steelblue", "coral", "gold",
                "mediumseagreen", "plum"]
    )
    plt.title("Parts de marché par produit",
              fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig("outputs/camembert_produits.png", dpi=150)
    plt.close()
    print("  ✔ Graphique camembert sauvegardé : outputs/camembert_produits.png")


# ----------------------------------------------------------
# PARTIE LOVECANNE
# ----------------------------------------------------------

def graphique_lignes(par_mois_df):
    """
    Graphique en lignes : évolution mensuelle des ventes.

    Paramètre:
        par_mois_df (DataFrame) : résultat de analyser_par_mois()
    """
    plt.figure(figsize=(10, 5))
    plt.plot(
        par_mois_df["mois"],
        par_mois_df["revenu_total"],
        marker="o",
        color="darkorange",
        linewidth=2,
        markersize=7
    )
    plt.title("Évolution des ventes par mois",
              fontsize=14, fontweight="bold")
    plt.xlabel("Mois")
    plt.ylabel("Revenu (HTG)")
    plt.xticks(rotation=45)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("outputs/lignes_mensuelles.png", dpi=150)
    plt.close()
    print("  ✔ Graphique lignes sauvegardé : outputs/lignes_mensuelles.png")
def graphique_comparatif(df: pd.DataFrame):
    """
    Graphique comparatif : évolution de chaque produit
    sur tous les mois dans un seul graphique.

    Paramètre:
        df (DataFrame) : données avec colonnes date et revenu
    """
    import matplotlib.pyplot as plt

    df = df.copy()
    df["mois"] = df["date"].dt.to_period("M").astype(str)

    produits = df["produit"].unique()

    plt.figure(figsize=(12, 6))
    for produit in produits:
        data = (
            df[df["produit"] == produit]
            .groupby("mois")["revenu"]
            .sum()
            .reset_index()
        )
        plt.plot(
            data["mois"],
            data["revenu"],
            marker="o",
            linewidth=2,
            markersize=6,
            label=produit
        )

    plt.title("Évolution comparative des produits par mois",
              fontsize=14, fontweight="bold")
    plt.xlabel("Mois")
    plt.ylabel("Revenu (HTG)")
    plt.xticks(rotation=45)
    plt.legend(title="Produits", loc="upper right")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig("outputs/comparatif_produits.png", dpi=150)
    plt.close()
    print("  ✔ Graphique comparatif sauvegardé : outputs/comparatif_produits.png")


def graphique_barres_empilees(df: pd.DataFrame):
    """
    Graphique barres empilées : contribution de chaque produit
    par mois.

    Paramètre:
        df (DataFrame) : données avec colonnes date et revenu
    """
    import matplotlib.pyplot as plt
    import numpy as np

    df = df.copy()
    df["mois"] = df["date"].dt.to_period("M").astype(str)

    pivot = (
        df.groupby(["mois", "produit"])["revenu"]
        .sum()
        .unstack(fill_value=0)
    )

    mois     = pivot.index.tolist()
    produits = pivot.columns.tolist()
    couleurs = ["steelblue", "coral", "gold",
                "mediumseagreen", "plum", "tomato"]

    x      = np.arange(len(mois))
    bottom = np.zeros(len(mois))

    plt.figure(figsize=(12, 6))
    for i, produit in enumerate(produits):
        valeurs = pivot[produit].values
        plt.bar(x, valeurs, bottom=bottom,
                label=produit,
                color=couleurs[i % len(couleurs)],
                edgecolor="white", linewidth=0.5)
        bottom += valeurs

    plt.title("Contribution des produits par mois (barres empilées)",
              fontsize=14, fontweight="bold")
    plt.xlabel("Mois")
    plt.ylabel("Revenu total (HTG)")
    plt.xticks(x, mois, rotation=45)
    plt.legend(title="Produits", loc="upper right")
    plt.grid(True, axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig("outputs/barres_empilees.png", dpi=150)
    plt.close()
    print("  ✔ Graphique barres empilées sauvegardé : outputs/barres_empilees.png")
