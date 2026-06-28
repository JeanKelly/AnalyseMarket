# =============================================================
# MODULE  : chargement.py
# AUTEUR  : Jean-Kelly
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 2.0 — Chargement universel (CSV, TXT, Excel)
# =============================================================

import pandas as pd
import os


# ----------------------------------------------------------
# COLONNES REQUISES pour le projet ventes
# ----------------------------------------------------------
COLONNES_REQUISES = ["date", "produit", "quantite", "prix_unitaire"]


def detecter_format(chemin: str) -> str:
    """
    Détecte automatiquement le format du fichier
    selon son extension.
    """
    _, extension = os.path.splitext(chemin.lower())
    formats = {
        ".csv"  : "csv",
        ".txt"  : "txt",
        ".xlsx" : "excel",
        ".xls"  : "excel",
    }
    return formats.get(extension, "inconnu")


def charger_fichier(chemin: str) -> pd.DataFrame:
    """
    Charge n'importe quel fichier (CSV, TXT, Excel)
    et retourne un DataFrame pandas.
    """
    format_fichier = detecter_format(chemin)

    try:
        if format_fichier == "csv":
            df = pd.read_csv(chemin)

        elif format_fichier == "txt":
            for separateur in [",", ";", "\t"]:
                df = pd.read_csv(chemin, sep=separateur)
                if df.shape[1] > 1:
                    break

        elif format_fichier == "excel":
            df = pd.read_excel(chemin)

        else:
            print(f"[ERREUR] Format non supporté : {chemin}")
            print("  Formats acceptés : .csv  .txt  .xlsx  .xls")
            return None

        return df

    except FileNotFoundError:
        print(f"[ERREUR] Fichier introuvable : {chemin}")
        return None

    except pd.errors.EmptyDataError:
        print("[ERREUR] Le fichier est vide.")
        return None

    except Exception as e:
        print(f"[ERREUR] Problème lors du chargement : {e}")
        return None

def detecter_colonnes_supplementaires(df: pd.DataFrame) -> list:
    """
    Détecte les colonnes présentes dans le fichier qui ne font
    pas partie des colonnes requises par le projet.

    Paramètre:
        df (DataFrame) : données chargées

    Retourne:
        list : noms des colonnes supplémentaires trouvées
    """
    supplementaires = [c for c in df.columns if c not in COLONNES_REQUISES]
    return supplementaires

def valider_colonnes(df: pd.DataFrame) -> bool:
    """
    Vérifie que toutes les colonnes requises sont présentes
    et que le fichier n'est pas vide.
    """
    manquantes = [c for c in COLONNES_REQUISES if c not in df.columns]

    if manquantes:
        print(f"[ERREUR] Colonnes manquantes : {manquantes}")
        print(f"  Colonnes trouvées : {list(df.columns)}")
        return False

    if df.empty:
        print("[ERREUR] Le fichier CSV est vide.")
        return False

    # Détecter les colonnes en plus (non bloquant)
    extra = detecter_colonnes_supplementaires(df)
    if extra:
        print(f"[INFO] Colonnes supplémentaires détectées et ignorées : {extra}")

    return True
def charger_donnees(chemin: str) -> pd.DataFrame:
    """
    Fonction principale — charge, valide et affiche
    un résumé des données chargées.

    Paramètre:
        chemin (str) : chemin vers le fichier

    Retourne:
        pd.DataFrame : données validées, ou None si erreur
    """
    print("=" * 50)
    print("   CHARGEMENT DES DONNÉES")
    print("=" * 50)
    print(f"  Fichier : {chemin}")
    print(f"  Format  : {detecter_format(chemin).upper()}")

    # 1. Charger le fichier
    df = charger_fichier(chemin)
    if df is None:
        return None

    # 2. Valider les colonnes requises
    if not valider_colonnes(df):
        return None

    # 3. Afficher le résumé
    print(f"\n  Lignes      : {df.shape[0]}")
    print(f"  Colonnes    : {df.shape[1]}")
    print("\n  Aperçu des premières lignes :")
    print(df.head())
    print("\n  Types de colonnes détectés :")
    print(df.dtypes)
    print("=" * 50)
    print("  ✔ Fichier chargé avec succès !")
    print("=" * 50)

    return df
