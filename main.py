# TOUJOU kòmanse ak sa anvan ou travay
#git pull

# Apre ou fini travay ou
# git add .
# git commit -m "Jour 2 - chargement.py Kelly"
# git push

#note pou project a
#Bon kesyon! Ann gade reyalite a
#Sa pwojè ou a ap ka fè nan finisman li (Jour 10):
#python main.py
#Epi li ap:

# Chaje ventes.csv otomatikman
# Netwaye done yo
# Kalkile revenu, stats, pa pwodui, pa mwa
# Kreye 3 grafik PNG nan outputs/
# Afiche rapò nan terminal


 # Sa li PA ap ka fè pou kounye a:

# Yon entèfas grafik (bouton, fenèt)
 #Chaje nenpòt fichier otomatikman
 #Dashboard entèaktif
 #Konekte ak yon baz done


# Men sa ou KAPAB ajoute apre pwojè a fini:
#NivoTeknolojiReziltaFasiltkinterFenèt pou chwazi fichier CSVMwayenStreamlitDashboard web konplèAvanseFlask + SQLAplikasyon web reyèl

#Egzanp ak Streamlit (apre pwojè a):
#Yon sèl kòmand:
#bashpip install streamlit
#streamlit run app.py
#Epi ou jwenn yon dashboard konplè nan navigatè kote biznis lan ka:

#Telechaje nenpòt CSV
#Wè grafik yo otomatikman
#Filtre pa dat, pwodui, mwa


#Mwen rekòmande:

#Apre soutènans — nou kreye vèsyon Streamlit ansanm
# =============================================================
# FICHIER : main.py
# AUTEUR  : Jean-Kelly
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 1.0 — Pipeline complet
# =============================================================

from modules.chargement import charger_donnees
from modules.nettoyage  import convertir_types, nettoyer_donnees, valider_donnees
from modules.calculs    import (
    calculer_revenu, get_stats,
    analyser_par_produit, ajouter_parts, get_produit_champion,
    analyser_par_jour, get_meilleur_jour,
    analyser_par_mois
)
from modules.graphiques import (
    graphique_barres, graphique_camembert, graphique_lignes
)
from modules.rapport    import (
    entete_rapport, generer_rapport, pied_rapport
)

if __name__ == "__main__":

    # ══════════════════════════════════════════
    # ETAPE 1 : Chargement
    # Lit le fichier CSV depuis data/ventes.csv
    # ══════════════════════════════════════════
    df = charger_donnees("data/ventes.csv")
    if df is None:
        print("Arrêt : fichier introuvable.")
        exit()

    # ══════════════════════════════════════════
    # ETAPE 2 : Nettoyage
    # - convertir_types() : date->datetime
    # - nettoyer_donnees() : supprime nulls
    # - valider_donnees()  : vérifye intégrité
    # ══════════════════════════════════════════
    df = convertir_types(df)
    df = nettoyer_donnees(df)
    if not valider_donnees(df):
        print("Arrêt : données invalides.")
        exit()

    # ══════════════════════════════════════════
    # ETAPE 3 : Calculs
    # - calculer_revenu() : ajoute colonne revenu
    # - get_stats()       : statistiques globales
    # - analyser_par_produit() + ajouter_parts()
    # - analyser_par_jour() + analyser_par_mois()
    # ══════════════════════════════════════════
    df          = calculer_revenu(df)
    stats       = get_stats(df)
    produits    = analyser_par_produit(df)
    produits    = ajouter_parts(produits)
    par_jour    = analyser_par_jour(df)
    par_mois    = analyser_par_mois(df)
    champion    = get_produit_champion(produits)
    meilleur_j  = get_meilleur_jour(par_jour)

    # ══════════════════════════════════════════
    # ETAPE 4 : Graphiques
    # Sauvegarde 3 PNG dans outputs/
    # ══════════════════════════════════════════
    graphique_barres(produits)
    graphique_camembert(produits)
    graphique_lignes(par_mois)

    # ══════════════════════════════════════════
    # ETAPE 5 : Rapport terminal
    # Affiche rapport complet avec statistiques
    # ══════════════════════════════════════════
    entete_rapport()
    generer_rapport(stats, champion, meilleur_j)
    pied_rapport()
