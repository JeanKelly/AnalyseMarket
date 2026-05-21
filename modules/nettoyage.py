# =============================================================
# MODULE  : nettoyage.py
# AUTEUR  : Jean-Kelly & Lovecanne
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 1.0 — Nettoyage et validation des données
# =============================================================

import pandas as pd


# ----------------------------------------------------------
# PARTIE JEAN-KELLY — convertir_types()
# ----------------------------------------------------------

def convertir_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convertit les colonnes du DataFrame vers les bons types.

    Paramètre:
        df (DataFrame) : données brutes chargées

    Retourne:
        pd.DataFrame : données avec types corrigés
    """
    df = df.copy()

    # Convertir 'date' en datetime
    df["date"] = pd.to_datetime(
        df["date"],
        format="%Y-%m-%d",
        errors="coerce"
    )

    # Convertir 'quantite' en numérique
    df["quantite"] = pd.to_numeric(
        df["quantite"], errors="coerce"
    )

    # Convertir 'prix_unitaire' en numérique
    df["prix_unitaire"] = pd.to_numeric(
        df["prix_unitaire"], errors="coerce"
    )

    print("=" * 50)
    print("   CONVERSION DES TYPES")
    print("=" * 50)
    print(df.dtypes)
    print("  ✔ Types convertis avec succès !")
    print("=" * 50)

    return df


# ----------------------------------------------------------
# PARTIE LOVECANNE — nettoyer_donnees() + valider_donnees()
# ----------------------------------------------------------

def nettoyer_donnees(df: pd.DataFrame) -> pd.DataFrame:
    """
    Supprime les lignes invalides du DataFrame.

    Paramètre:
        df (DataFrame) : données après conversion des types

    Retourne:
        pd.DataFrame : données nettoyées
    """
    df = df.copy()
    avant = len(df)

    # Supprimer les lignes avec valeurs nulles
    df = df.dropna()

    # Supprimer les lignes où quantite ou prix <= 0
    df = df[df["quantite"] > 0]
    df = df[df["prix_unitaire"] > 0]

    lignes_supprimees = avant - len(df)

    print("=" * 50)
    print("   NETTOYAGE DES DONNÉES")
    print("=" * 50)
    print(f"  Lignes avant    : {avant}")
    print(f"  Lignes après    : {len(df)}")
    print(f"  Lignes supprimées : {lignes_supprimees}")
    print("=" * 50)

    return df


def valider_donnees(df: pd.DataFrame) -> bool:
    """
    Vérifie que le DataFrame est propre et valide.

    Paramètre:
        df (DataFrame) : données nettoyées

    Retourne:
        bool : True si données valides, False sinon
    """
    print("=" * 50)
    print("   VALIDATION DES DONNÉES")
    print("=" * 50)

    # Vérifier valeurs nulles
    if df.isnull().sum().sum() > 0:
        print("  ✘ Valeurs nulles détectées !")
        return False

    # Vérifier quantites positives
    if (df["quantite"] <= 0).any():
        print("  ✘ Quantités négatives détectées !")
        return False

    # Vérifier prix positifs
    if (df["prix_unitaire"] <= 0).any():
        print("  ✘ Prix négatifs détectés !")
        return False

    print("  ✔ Données valides — aucune anomalie !")
    print("=" * 50)
    return True

