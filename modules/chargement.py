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

    Paramètre:
        chemin (str) : chemin vers le fichier

    Retourne:
        str : 'csv', 'excel', 'txt' ou 'inconnu'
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

    Paramètre:
        chemin (str) : chemin vers le fichier

    Retourne:
        pd.DataFrame : données chargées, ou None si erreur
    """
    format_fichier = detecter_format(chemin)

    try:
        if format_fichier == "csv":
            df = pd.read_csv(chemin)

        elif format_fichier == "txt":
            # Essaye virgule, puis point-virgule, puis tabulation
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


def valider_colonnes(df: pd.DataFrame, colonnes: list) -> bool:
    """
    Vérifie que toutes les colonnes requises
    sont présentes dans le DataFrame.

    Paramètres:
        df      (DataFrame) : données chargées
        colonnes (list)     : liste des colonnes requises

    Retourne:
        bool : True si toutes les colonnes sont présentes
    """
    manquantes = [col for col in colonnes if col not in df.columns]

    if manquantes:
        print(f"[ERREUR] Colonnes manquantes : {manquantes}")
        print(f"  Colonnes trouvées : {list(df.columns)}")
        return False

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
    if not valider_colonnes(df, COLONNES_REQUISES):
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