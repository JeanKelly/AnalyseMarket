# modules/exploration.py
import pandas as pd


def explorer_donnees(df):
    # Diagnostique les anomalies du DataFrame
    print("=== Diagnostic des données ===")

    # 1. Valeurs nulles par colonne
    nulls = df.isnull().sum()
    print("\n--- Valeurs nulles par colonne ---")
    print(nulls)
    print(f"Total nulls : {nulls.sum()}")

    # 2. Types de chaque colonne
    print("\n--- Types détectés ---")
    print(df.dtypes)

    # 3. Statistiques descriptives
    print("\n--- Statistiques descriptives ---")
    print(df.describe())

    # 4. Valeurs uniques par colonne
    print("\n--- Valeurs uniques ---")
    for col in df.columns:
        print(f"  {col} : {df[col].nunique()} valeurs uniques")

        # 5. Lignes en double
    doublons = df.duplicated().sum()
    print(f"\nLignes en double : {doublons}")

    return nulls

