# =============================================================
# FICHIER : main.py
# AUTEUR  : Jean-Kelly
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 2.0 — Pipeline complet avec sélection de fichier
# =============================================================

import tkinter as tk
from tkinter import filedialog

from modules.chargement import charger_donnees
from modules.nettoyage  import convertir_types, nettoyer_donnees, valider_donnees
from modules.calculs    import (
    calculer_revenu, get_stats,
    analyser_par_produit, ajouter_parts, get_produit_champion,
    analyser_par_jour, get_meilleur_jour,
    analyser_par_mois
)
from modules.graphiques import (
    graphique_barres, graphique_camembert, graphique_lignes,
    graphique_comparatif, graphique_barres_empilees
)
from modules.rapport import (
    entete_rapport, generer_rapport, pied_rapport, exporter_pdf
)
if __name__ == "__main__":

    # ══════════════════════════════════════════════════════
    # ETAPE 1 : CHARGEMENT
    # Fenèt pou chwazi nenpòt fichier (CSV, Excel, TXT)
    # Retourne un DataFrame pandas ou None si erreur
    # Vérifie les colonnes requises automatiquement
    # ══════════════════════════════════════════════════════
    root = tk.Tk()
    root.withdraw()

    print("\nChwazi fichier done ou a...")
    chemin = filedialog.askopenfilename(
        title="Chwazi fichier ventes ou a",
        filetypes=[
            ("Tout fichier sipòte", "*.csv *.txt *.xlsx *.xls"),
            ("CSV files",   "*.csv"),
            ("Excel files", "*.xlsx *.xls"),
            ("Text files",  "*.txt"),
        ]
    )

    if not chemin:
        print("Okenn fichier chwazi. Pwogramme ap kanpe.")
        exit()

    df = charger_donnees(chemin)
    if df is None:
        print("Arrêt : fichier introuvable ou invalide.")
        exit()

    # ══════════════════════════════════════════════════════
    # ETAPE 2 : NETTOYAGE
    # - convertir_types() : date->datetime, quantite->int
    # - nettoyer_donnees() : supprime nulls et valeurs <= 0
    # - valider_donnees()  : vérifye intégrité finale
    # ══════════════════════════════════════════════════════
    df = convertir_types(df)
    df = nettoyer_donnees(df)
    if not valider_donnees(df):
        print("Arrêt : données invalides.")
        exit()

    # ══════════════════════════════════════════════════════
    # ETAPE 3 : CALCULS
    # - calculer_revenu() : ajoute colonne revenu
    # - get_stats()       : statistiques globales
    # - analyser_par_produit() + ajouter_parts()
    # - analyser_par_jour() + analyser_par_mois()
    # ══════════════════════════════════════════════════════
    df         = calculer_revenu(df)
    stats      = get_stats(df)
    produits   = analyser_par_produit(df)
    produits   = ajouter_parts(produits)
    par_jour   = analyser_par_jour(df)
    par_mois   = analyser_par_mois(df)
    champion   = get_produit_champion(produits)
    meilleur_j = get_meilleur_jour(par_jour)

    # ══════════════════════════════════════════════════════
    # ETAPE 4 : GRAPHIQUES
    # Sauvegarde 3 PNG dans outputs/
    # barres_produits.png / camembert_produits.png
    # lignes_mensuelles.png
    # ══════════════════════════════════════════════════════
    graphique_barres(produits)
    graphique_camembert(produits)
    graphique_lignes(par_mois)
    graphique_comparatif(df)
    graphique_barres_empilees(df)
    # ══════════════════════════════════════════════════════
    # ETAPE 5 : RAPPORT TERMINAL
    # Affiche rapport complet avec statistiques finales
    # ══════════════════════════════════════════════════════
    entete_rapport()
    generer_rapport(stats, champion, meilleur_j)
    pied_rapport()

    exporter_pdf(stats, champion, meilleur_j, produits, par_mois)