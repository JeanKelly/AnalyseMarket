# =============================================================
# MODULE  : calculs.py
# AUTEUR  : Jean-Kelly & Lovecanne
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 1.0 — Calculs de base et statistiques globales
# =============================================================

import pandas as pd


# ----------------------------------------------------------
# PARTIE JEAN-KELLY — calculer_revenu(), revenu_total(),
#                     revenu_max()
# ----------------------------------------------------------

def calculer_revenu(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ajoute une colonne 'revenu' au DataFrame.
    revenu = quantite × prix_unitaire

    Paramètre:
        df (DataFrame) : données nettoyées

    Retourne:
        pd.DataFrame : DataFrame enrichi avec colonne revenu
    """
    df = df.copy()
    df["revenu"] = df["quantite"] * df["prix_unitaire"]

    print("=" * 50)
    print("   CALCUL DES REVENUS")
    print("=" * 50)
    print("  Colonne 'revenu' ajoutée avec succès !")
    print(f"  Aperçu :")
    print(df[["produit", "quantite",
              "prix_unitaire", "revenu"]].head())
    print("=" * 50)

    return df


def revenu_total(df: pd.DataFrame) -> float:
    """
    Calcule le revenu total de toutes les ventes.

    Retourne:
        float : somme de tous les revenus
    """
    return df["revenu"].sum()


def revenu_max(df: pd.DataFrame) -> float:
    """
    Retourne le revenu maximum d'une seule vente.

    Retourne:
        float : valeur maximale de la colonne revenu
    """
    return df["revenu"].max()


# ----------------------------------------------------------
# PARTIE LOVECANNE — get_stats()
# ----------------------------------------------------------

def get_stats(df: pd.DataFrame) -> dict:
    """
    Calcule et retourne les statistiques globales
    des ventes sous forme de dictionnaire.

    Paramètre:
        df (DataFrame) : données avec colonne revenu

    Retourne:
        dict : statistiques complètes des ventes
    """
    stats = {
        "revenu_total"    : df["revenu"].sum(),
        "revenu_moyen"    : df["revenu"].mean(),
        "revenu_max"      : df["revenu"].max(),
        "nb_transactions" : len(df),
        "qte_totale"      : df["quantite"].sum(),
    }


    print("=" * 50)
    print("   STATISTIQUES GLOBALES")
    print("=" * 50)
    print(f"  Revenu total     : {stats['revenu_total']:>10,.2f} HTG")
    print(f"  Revenu moyen     : {stats['revenu_moyen']:>10,.2f} HTG")
    print(f"  Revenu max/vente : {stats['revenu_max']:>10,.2f} HTG")
    print(f"  Nb transactions  : {stats['nb_transactions']:>10}")
    print(f"  Qté totale       : {stats['qte_totale']:>10}")
    print("=" * 50)

    return stats
# ----------------------------------------------------------
# PARTIE JEAN-KELLY — Jour 5
# ----------------------------------------------------------

def analyser_par_produit(df: pd.DataFrame) -> pd.DataFrame:
    """
    Revenu total par produit, trie du plus au moins rentable.

    Paramètre:
        df (DataFrame) : données avec colonne revenu

    Retourne:
        pd.DataFrame : produits triés par revenu décroissant
    """
    produits = (
        df.groupby("produit")["revenu"]
          .sum()
          .reset_index()
          .sort_values("revenu", ascending=False)
    )
    produits.columns = ["produit", "revenu_total"]

    print("=" * 50)
    print("   ANALYSE PAR PRODUIT")
    print("=" * 50)
    print(produits.to_string(index=False))
    print("=" * 50)

    return produits


def get_produit_champion(produits_df: pd.DataFrame) -> str:
    """
    Retourne le nom du produit le plus rentable.

    Retourne:
        str : nom du produit champion
    """
    return produits_df.iloc[0]["produit"]


# ----------------------------------------------------------
# PARTIE LOVECANNE — Jour 5
# ----------------------------------------------------------

def ajouter_parts(produits_df: pd.DataFrame) -> pd.DataFrame:
    """
    Ajoute colonne part_pct (%) à chaque produit.

    Paramètre:
        produits_df (DataFrame) : résultat de analyser_par_produit()

    Retourne:
        pd.DataFrame : avec colonne part_pct ajoutée
    """
    produits_df = produits_df.copy()
    total = produits_df["revenu_total"].sum()
    produits_df["part_pct"] = (
        produits_df["revenu_total"] / total * 100
    ).round(2)

    print("=" * 50)
    print("   PARTS DE MARCHÉ (%)")
    print("=" * 50)
    print(produits_df.to_string(index=False))
    print("=" * 50)

    return produits_df