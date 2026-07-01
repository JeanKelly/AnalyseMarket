# =============================================================
# MODULE  : alertes.py
# AUTEUR  : Jean-Kelly
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 1.0 — Système d'alertes automatiques
# =============================================================

import os
from datetime import datetime


def verifier_alertes(df, produits_df, stats,
                     seuil_qte=5, seuil_revenu=1000):
    """
    Vérifie les anomalies et génère des alertes.

    Paramètres:
        df          (DataFrame) : données complètes
        produits_df (DataFrame) : analyse par produit
        stats       (dict)      : statistiques globales
        seuil_qte   (int)       : quantité minimum par vente
        seuil_revenu(float)     : revenu minimum par vente

    Retourne:
        list : liste des alertes détectées
    """
    alertes = []

    # ── Alèt 1 : Vant ak kantite trè ba ──────────────────
    ventes_basses = df[df["quantite"] < seuil_qte]
    for _, row in ventes_basses.iterrows():
        msg = (f"[QUANTITÉ FAIBLE] {row['produit']} — "
               f"{row['quantite']} unités le {str(row['date'])[:10]}")
        alertes.append(msg)

    # ── Alèt 2 : Vant ak revenu ba ────────────────────────
    ventes_rev_bas = df[df["revenu"] < seuil_revenu]
    for _, row in ventes_rev_bas.iterrows():
        msg = (f"[REVENU FAIBLE] {row['produit']} — "
               f"{row['revenu']:,.2f} HTG le {str(row['date'])[:10]}")
        alertes.append(msg)

    # ── Alèt 3 : Pwodui ki vann mwens pase mwayen ────────
    moy = produits_df["revenu_total"].mean()
    faibles = produits_df[produits_df["revenu_total"] < moy * 0.7]
    for _, row in faibles.iterrows():
        msg = (f"[PRODUIT SOUS-PERFORMANT] {row['produit']} — "
               f"Revenu {row['revenu_total']:,.2f} HTG "
               f"(moy: {moy:,.2f} HTG)")
        alertes.append(msg)

    return alertes


def afficher_alertes(alertes):
    """
    Affiche les alertes dans le terminal.

    Paramètre:
        alertes (list) : liste des alertes
    """
    print("=" * 50)
    print("   ALERTES AUTOMATIQUES")
    print("=" * 50)

    if not alertes:
        print("  ✔ Aucune alerte — tout est normal !")
    else:
        print(f"  ⚠  {len(alertes)} alerte(s) détectée(s) :\n")
        for alerte in alertes:
            print(f"  • {alerte}")

    print("=" * 50)


def exporter_alertes(alertes):
    """
    Sauvegarde les alertes dans outputs/alertes.txt

    Paramètre:
        alertes (list) : liste des alertes
    """
    os.makedirs("outputs", exist_ok=True)
    chemin = "outputs/alertes.txt"

    with open(chemin, "w", encoding="utf-8") as f:
        f.write("=" * 50 + "\n")
        f.write("   RAPPORT D'ALERTES\n")
        f.write(f"   Généré le : "
                f"{datetime.now().strftime('%d/%m/%Y à %H:%M')}\n")
        f.write("=" * 50 + "\n\n")

        if not alertes:
            f.write("  ✔ Aucune alerte — tout est normal !\n")
        else:
            f.write(f"  {len(alertes)} alerte(s) détectée(s) :\n\n")
            for alerte in alertes:
                f.write(f"  • {alerte}\n")

    print(f"  Alertes sauvegardées : {chemin}")