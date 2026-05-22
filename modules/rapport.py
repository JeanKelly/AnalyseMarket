# =============================================================
# MODULE  : rapport.py
# AUTEUR  : Jean-Kelly & Lovecanne
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 1.0 — Rapport terminal complet
# =============================================================

from datetime import datetime


# ----------------------------------------------------------
# PARTIE JEAN-KELLY
# ----------------------------------------------------------

def generer_rapport(stats, champion, meilleur_jour):
    """
    Affiche le rapport principal des ventes.

    Paramètres:
        stats        (dict) : statistiques globales (get_stats)
        champion     (str)  : produit le plus rentable
        meilleur_jour(str)  : meilleur jour de la semaine
    """
    print("=" * 45)
    print("   RAPPORT — ANALYSE DES VENTES")
    print("=" * 45)
    print(f"\n  Revenu total      : {stats['revenu_total']:>10,.2f} HTG")
    print(f"  Revenu moyen/vte  : {stats['revenu_moyen']:>10,.2f} HTG")
    print(f"  Revenu max/vte    : {stats['revenu_max']:>10,.2f} HTG")
    print(f"  Nb transactions   : {stats['nb_transactions']:>10}")
    print(f"  Qté totale vendue : {stats['qte_totale']:>10}")
    print(f"\n  Produit champion  : {champion}")
    print(f"  Meilleur jour     : {meilleur_jour}")
    print("=" * 45)


# ----------------------------------------------------------
# PARTIE LOVECANNE
# ----------------------------------------------------------

def entete_rapport():
    """Affiche l'en-tête du rapport avec date et heure."""
    maintenant = datetime.now()
    date_str   = maintenant.strftime("%d/%m/%Y à %H:%M")

    print("\n" + "*" * 45)
    print("  Analyse des Ventes — Petit Commerce")
    print(f"  Généré le : {date_str}")
    print("*" * 45 + "\n")


def pied_rapport():
    """Affiche le pied de rapport."""
    print("\n" + "=" * 45)
    print("  Graphiques sauvegardés dans outputs/")
    print("  Groupe Innovators — Université Inuka")
    print("=" * 45 + "\n")