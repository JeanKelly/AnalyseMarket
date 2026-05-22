# =============================================================
# MODULE  : graphiques.py
# AUTEUR  : Jean-Kelly & Lovecanne
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 1.0 — Graphiques Matplotlib
# =============================================================

import matplotlib.pyplot as plt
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
