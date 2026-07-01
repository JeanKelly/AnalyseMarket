# =============================================================
# FICHIER : app_web.py
# AUTEUR  : Jean-Kelly
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 1.1 — Dashboard Streamlit (FR)
# =============================================================

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import tempfile
import os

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
from modules.rapport    import exporter_pdf
from modules.alertes    import verifier_alertes, exporter_alertes

# ── Configuration de la page ──────────────────────────────
st.set_page_config(
    page_title="Analyse des Ventes — Inuka",
    page_icon="📊",
    layout="wide"
)

# ── En-tête ───────────────────────────────────────────────
st.markdown("""
    <div style='background-color:#1565C0; padding:20px; border-radius:8px;
                text-align:center; margin-bottom:20px'>
        <h1 style='color:white; margin:0'>📊 ANALYSE DES VENTES</h1>
        <p style='color:#BBDEFB; margin:0'>Groupe Innovators — Université Inuka</p>
    </div>
""", unsafe_allow_html=True)

# ── Importation du fichier ────────────────────────────────
st.subheader("📂 Importer votre fichier de données")
fichier = st.file_uploader(
    "Glissez-déposez ou sélectionnez un fichier CSV, Excel ou TXT",
    type=["csv", "xlsx", "xls", "txt"]
)

if fichier is not None:

    # Sauvegarde temporaire du fichier
    suffix = os.path.splitext(fichier.name)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(fichier.read())
        chemin_tmp = tmp.name

    # ── Chargement ──────────────────────────────────────────
    with st.spinner("Chargement des données en cours..."):
        df = charger_donnees(chemin_tmp)

    if df is None:
        st.error("❌ Le fichier est invalide ou certaines colonnes sont manquantes.")
        st.stop()

    # ── Nettoyage ───────────────────────────────────────────
    with st.spinner("Nettoyage et validation des données..."):
        df = convertir_types(df)
        df = nettoyer_donnees(df)
        if not valider_donnees(df):
            st.error("❌ Les données contenues dans ce fichier ne sont pas valides.")
            st.stop()

    # ── Calculs ─────────────────────────────────────────────
    df         = calculer_revenu(df)
    stats      = get_stats(df)
    produits   = analyser_par_produit(df)
    produits   = ajouter_parts(produits)
    par_jour   = analyser_par_jour(df)
    par_mois   = analyser_par_mois(df)
    champion   = get_produit_champion(produits)
    meilleur_j = get_meilleur_jour(par_jour)

    st.success(f"✔ Fichier **{fichier.name}** importé avec succès — {len(df)} lignes traitées.")

    # ── Statistiques globales ───────────────────────────────
    st.subheader("📋 Statistiques globales")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Revenu total",           f"{stats['revenu_total']:,.0f} HTG")
    col2.metric("Revenu moyen / vente",   f"{stats['revenu_moyen']:,.0f} HTG")
    col3.metric("Nombre de transactions", stats['nb_transactions'])
    col4.metric("Produit le plus performant", champion)

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("Revenu max / vente",       f"{stats['revenu_max']:,.0f} HTG")
    col6.metric("Quantité totale vendue",   stats['qte_totale'])
    col7.metric("Meilleur jour de vente",   meilleur_j)
    col8.metric("Nombre de produits",       len(produits))

    # ── Analyse par produit ──────────────────────────────────
    st.subheader("🏆 Analyse par produit")
    col_a, col_b = st.columns(2)
    with col_a:
        st.dataframe(produits, use_container_width=True)
    with col_b:
        fig, ax = plt.subplots(figsize=(5, 4))
        ax.pie(produits["revenu_total"],
               labels=produits["produit"],
               autopct="%1.1f%%", startangle=140,
               colors=["steelblue","coral","gold","mediumseagreen","plum"])
        ax.set_title("Répartition des parts de marché")
        st.pyplot(fig)
        plt.close()

    # ── Visualisations ────────────────────────────────────────
    st.subheader("📈 Visualisations")

    col_g1, col_g2 = st.columns(2)

    with col_g1:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.bar(produits["produit"], produits["revenu_total"],
               color="steelblue", edgecolor="white")
        ax.set_title("Revenu total par produit")
        ax.set_ylabel("Revenu (HTG)")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    with col_g2:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(par_mois["mois"], par_mois["revenu_total"],
                marker="o", color="darkorange", linewidth=2)
        ax.set_title("Évolution mensuelle des ventes")
        ax.set_ylabel("Revenu (HTG)")
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    # Graphique comparatif
    st.subheader("📊 Évolution comparative des produits")
    df_comp = df.copy()
    df_comp["mois"] = df_comp["date"].dt.to_period("M").astype(str)
    fig, ax = plt.subplots(figsize=(10, 5))
    for produit in df_comp["produit"].unique():
        data = (df_comp[df_comp["produit"] == produit]
                .groupby("mois")["revenu"].sum().reset_index())
        ax.plot(data["mois"], data["revenu"],
                marker="o", linewidth=2, label=produit)
    ax.set_title("Évolution comparative des produits par mois")
    ax.set_ylabel("Revenu (HTG)")
    ax.legend(title="Produits")
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

    # ── Alertes automatiques ─────────────────────────────────
    st.subheader("⚠️ Alertes automatiques")
    alertes = verifier_alertes(df, produits, stats)

    if not alertes:
        st.success("✔ Aucune alerte détectée — toutes les données sont dans la normale.")
    elif len(alertes) <= 3:
        for a in alertes:
            st.warning(a)
    else:
        for a in alertes:
            st.error(a)

    # ── Rapport PDF ───────────────────────────────────────────
    st.subheader("📄 Rapport PDF")

    os.makedirs("outputs", exist_ok=True)
    graphique_barres(produits)
    graphique_camembert(produits)
    graphique_lignes(par_mois)
    graphique_comparatif(df)
    graphique_barres_empilees(df)
    exporter_pdf(stats, champion, meilleur_j, produits, par_mois)
    exporter_alertes(alertes)

    with open("outputs/rapport_ventes.pdf", "rb") as f:
        st.download_button(
            label="📥 Télécharger le rapport PDF",
            data=f,
            file_name=f"rapport_ventes_{fichier.name}.pdf",
            mime="application/pdf"
        )

    # Nettoyage du fichier temporaire
    os.unlink(chemin_tmp)

else:
    st.info("👆 Importez un fichier CSV, Excel ou TXT ci-dessus pour démarrer l'analyse.")