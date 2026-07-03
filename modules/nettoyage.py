# =============================================================
# MODULE  : nettoyage.py
# AUTEUR  : Jean-Kelly & Lovecanne
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 2.0 — Nettoyage avanse + normalisation
# =============================================================

import pandas as pd
import unicodedata
import re


# ----------------------------------------------------------
# FONKSYON ITILITE — Nòmalizasyon tèks
# ----------------------------------------------------------

def _normaliser_texte(texte: str) -> str:
    """
    Retire aksan, majiskil, espas — pou konpare tèks
    san pwoblèm majiskil/miniskil.
    """
    if not isinstance(texte, str):
        return ""
    texte = unicodedata.normalize("NFD", texte)
    texte = "".join(c for c in texte
                    if unicodedata.category(c) != "Mn")
    return texte.strip().lower()


def normaliser_produits(df: pd.DataFrame) -> pd.DataFrame:
    """
    Nòmalize non pwodui yo:
    - RIZ, riz, Riz → Riz (Title Case)
    - Retire espas devan/dèyè
    - Retire 's' nan bout si se pliryèl evidan
      (mo ki gen 4+ lèt: Rizs→Riz, Huiles→Huile)

    Paramètre:
        df (DataFrame) : done ak kolòn 'produit'

    Retourne:
        pd.DataFrame : done ak non pwodui nòmalize
    """
    df = df.copy()

    def _nettoye_non(non):
        if not isinstance(non, str):
            return non
        non = non.strip().title()
        # Retire 's' final si mo gen 4+ lèt (pliryèl evidan)
        if len(non) >= 5 and non.endswith("s"):
            non = non[:-1]
        return non

    avant  = df["produit"].unique().tolist()
    df["produit"] = df["produit"].apply(_nettoye_non)
    apre   = df["produit"].unique().tolist()

    # Montre si gen chanjman
    chanjman = {a: b for a, b in
                zip(df["produit"].apply(lambda x: x).unique(),
                    apre) if a != b}

    print("=" * 50)
    print("   NORMALISATION DES PRODUITS")
    print("=" * 50)
    print(f"  Produits detekte : {apre}")
    if chanjman:
        print(f"  Chanjman fèt    : {chanjman}")
    else:
        print("  ✔ Okenn chanjman nesesè")
    print("=" * 50)

    return df


# ----------------------------------------------------------
# PARTIE JEAN-KELLY — convertir_types()
# ----------------------------------------------------------

def _detecter_format_date(serie: pd.Series) -> str:
    """
    Eseye plizyè fòma dat epi retounen
    sa ki parse plis valè san NaT.

    Fòma eseye (nan lòd):
        AAAA-MM-JJ  →  %Y-%m-%d
        JJ-MM-AAAA  →  %d-%m-%Y
        MM-JJ-AAAA  →  %m-%d-%Y
        JJ/MM/AAAA  →  %d/%m/%Y
        MM/JJ/AAAA  →  %m/%d/%Y

    Retourne:
        str : meilleur fòma jwenn
    """
    formats_a_eseye = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%m-%d-%Y",
        "%d/%m/%Y",
        "%m/%d/%Y",
    ]

    meilleur_fmt   = "%Y-%m-%d"
    meilleur_score = -1

    for fmt in formats_a_eseye:
        try:
            parse = pd.to_datetime(serie, format=fmt, errors="coerce")
            score = parse.notna().sum()
            if score > meilleur_score:
                meilleur_score = score
                meilleur_fmt   = fmt
        except Exception:
            continue

    return meilleur_fmt


def convertir_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convertit les colonnes du DataFrame vers les bons types.
    Détecte automatiquement le format de date.

    Paramètre:
        df (DataFrame) : données brutes chargées

    Retourne:
        pd.DataFrame : données avec types corrigés
    """
    df = df.copy()

    # Detecte ak konvèti dat otomatikman
    fmt_date = _detecter_format_date(df["date"])
    df["date"] = pd.to_datetime(
        df["date"], format=fmt_date, errors="coerce"
    )

    # Konvèti kantite ak pri
    df["quantite"]      = pd.to_numeric(df["quantite"],
                                         errors="coerce")
    df["prix_unitaire"] = pd.to_numeric(df["prix_unitaire"],
                                         errors="coerce")

    print("=" * 50)
    print("   CONVERSION DES TYPES")
    print("=" * 50)
    print(f"  Format dat detekte : {fmt_date}")
    print(df.dtypes)
    print("  ✔ Types convertis avec succès !")
    print("=" * 50)

    return df


# ----------------------------------------------------------
# PARTIE LOVECANNE — nettoyer_donnees() + valider_donnees()
# ----------------------------------------------------------

def nettoyer_donnees(df: pd.DataFrame) -> pd.DataFrame:
    """
    Nòmalize pwodui yo epi retire liy invalide
    ak eksplikasyon poukisa chak liy retire.

    Paramètre:
        df (DataFrame) : données après conversion des types

    Retourne:
        pd.DataFrame : données nettoyées
    """
    df    = df.copy()
    avant = len(df)

    # 1. Nòmalize non pwodui yo anvan tout bagay
    df = normaliser_produits(df)

    # 2. Idantifye rezon retrè chak liy
    raisons = []
    for _, row in df.iterrows():
        r = []
        if pd.isna(row["date"]):
            r.append("dat envalid")
        if pd.isna(row["quantite"]) or row["quantite"] <= 0:
            r.append("kantite envalid/negativ")
        if pd.isna(row["prix_unitaire"]) or row["prix_unitaire"] <= 0:
            r.append("pri envalid/negatif")
        if pd.isna(row["produit"]) or str(row["produit"]).strip() == "":
            r.append("non pwodui vid")
        raisons.append(", ".join(r) if r else "")

    df["_raison_retire"] = raisons

    # 3. Montre liy ki pral retire yo
    liy_retire = df[df["_raison_retire"] != ""]
    if not liy_retire.empty:
        print("=" * 50)
        print("   LIGNES RETIRÉES — RAISONS")
        print("=" * 50)
        for idx, row in liy_retire.iterrows():
            print(f"  Liy {idx} : {row['_raison_retire']}")
        print("=" * 50)

    # 4. Retire liy invalide yo
    df = df[df["_raison_retire"] == ""].drop(
        columns=["_raison_retire"])

    lignes_supprimees = avant - len(df)

    print("=" * 50)
    print("   NETTOYAGE DES DONNÉES")
    print("=" * 50)
    print(f"  Lignes avant      : {avant}")
    print(f"  Lignes après      : {len(df)}")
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

    if df.isnull().sum().sum() > 0:
        print("  ✘ Valeurs nulles détectées !")
        return False

    if (df["quantite"] <= 0).any():
        print("  ✘ Quantités négatives détectées !")
        return False

    if (df["prix_unitaire"] <= 0).any():
        print("  ✘ Prix négatifs détectés !")
        return False

    print("  ✔ Données valides — aucune anomalie !")
    print("=" * 50)
    return True