# =============================================================
# FICHIER : app_web.py
# AUTEUR  : Jean-Kelly
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 2.0 — Dashboard Streamlit (identité visuelle personnalisée)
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
    page_title="AnalyseMarket — Université Inuka",
    page_icon="◆",
    layout="wide"
)

# ── Palette et typographie du projet ──────────────────────
INK      = "#1A2238"
BG       = "#FAFAF8"
ACCENT   = "#C08A3E"
ACCENT_2 = "#2F5233"
MUTED    = "#8B8778"
DANGER   = "#B23A2E"
CARD_BG  = "#FFFFFF"
BORDER   = "#E4E1D8"

PALETTE_GRAPHIQUES = ["#C08A3E", "#2F5233", "#8B5E3C", "#4A6FA5", "#8B8778", "#B23A2E"]

plt.rcParams.update({
    "font.family":      "Georgia",
    "axes.edgecolor":   BORDER,
    "axes.labelcolor":  INK,
    "text.color":       INK,
    "xtick.color":      INK,
    "ytick.color":      INK,
    "axes.titleweight": "bold",
    "axes.titlesize":   12,
    "figure.facecolor": BG,
    "axes.facecolor":   BG,
    "savefig.facecolor": BG,
    "axes.grid":        True,
    "grid.color":       BORDER,
    "grid.linestyle":   "--",
    "grid.alpha":       0.6,
})

# ── Habillage visuel global (CSS personnalisé) ────────────
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600;9..144,700&family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
        color: {INK};
    }}

    .stApp {{
        background-color: {BG};
    }}

    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}

    h1, h2, h3 {{
        font-family: 'Fraunces', serif !important;
        color: {INK} !important;
        letter-spacing: -0.01em;
    }}

    /* Bandeau d'en-tête */
    .banniere {{
        background: {INK};
        padding: 36px 40px;
        border-radius: 4px;
        margin-bottom: 28px;
        border-left: 4px solid {ACCENT};
    }}
    .banniere h1 {{
        color: #FAFAF8 !important;
        font-size: 2.1rem;
        margin: 0;
        font-weight: 600;
    }}
    .banniere p {{
        color: {MUTED};
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.82rem;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        margin: 6px 0 0 0;
    }}

    /* Étiquette de section, style éditorial */
    .eyebrow {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.75rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: {ACCENT};
        border-bottom: 1px solid {BORDER};
        padding-bottom: 8px;
        margin: 32px 0 16px 0;
    }}

    /* Cartes KPI */
    .kpi-card {{
        background: {CARD_BG};
        border: 1px solid {BORDER};
        border-left: 3px solid {ACCENT};
        border-radius: 3px;
        padding: 16px 18px;
        margin-bottom: 12px;
    }}
    .kpi-label {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: {MUTED};
        margin-bottom: 6px;
    }}
    .kpi-value {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 1.35rem;
        font-weight: 600;
        color: {INK};
    }}

    /* Cartes d'alerte personnalisées */
    .alerte-card {{
        font-family: 'Inter', sans-serif;
        font-size: 0.88rem;
        padding: 10px 14px;
        border-radius: 3px;
        margin-bottom: 8px;
        border-left: 3px solid;
    }}
    .alerte-ok {{
        background: #F1F5F1;
        border-color: {ACCENT_2};
        color: {ACCENT_2};
    }}
    .alerte-attention {{
        background: #FBF3E6;
        border-color: {ACCENT};
        color: #7A5A22;
    }}
    .alerte-critique {{
        background: #FBEAE8;
        border-color: {DANGER};
        color: {DANGER};
    }}

    /* Bouton de téléchargement */
    .stDownloadButton button {{
        background-color: {INK} !important;
        color: {BG} !important;
        border-radius: 3px !important;
        border: none !important;
        font-family: 'IBM Plex Mono', monospace !important;
        letter-spacing: 0.04em;
    }}
    .stDownloadButton button:hover {{
        background-color: {ACCENT} !important;
        color: {INK} !important;
    }}

    /* Zone de dépôt de fichier */
    [data-testid="stFileUploader"] section {{
        background: {CARD_BG};
        border: 1px dashed {BORDER};
        border-radius: 3px;
    }}

    /* Tableaux */
    [data-testid="stDataFrame"] {{
        border: 1px solid {BORDER};
        border-radius: 3px;
    }}
</style>
""", unsafe_allow_html=True)


def carte_kpi(label: str, valeur: str) -> str:
    """Retourne le HTML d'une carte indicateur (style tableau de bord)."""
    return f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{valeur}</div>
        </div>
    """


def carte_alerte(texte: str, niveau: str) -> str:
    """Retourne le HTML d'une carte d'alerte. niveau: ok / attention / critique"""
    classe = {"ok": "alerte-ok", "attention": "alerte-attention", "critique": "alerte-critique"}[niveau]
    return f'<div class="alerte-card {classe}">{texte}</div>'


# ── En-tête ───────────────────────────────────────────────
st.markdown(f"""
    <div class="banniere">
        <h1>AnalyseMarket</h1>
        <p>Groupe Innovators — Université Inuka</p>
    </div>
""", unsafe_allow_html=True)

# ── Importation du fichier ────────────────────────────────
st.markdown('<div class="eyebrow">Source des données</div>', unsafe_allow_html=True)
fichier = st.file_uploader(
    "Sélectionnez un fichier CSV, Excel ou TXT",
    type=["csv", "xlsx", "xls", "txt"],
    label_visibility="collapsed"
)

if fichier is not None:

    suffix = os.path.splitext(fichier.name)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(fichier.read())
        chemin_tmp = tmp.name

    with st.spinner("Chargement des données en cours..."):
        df = charger_donnees(chemin_tmp)

    if df is None:
        st.error("Le fichier est invalide ou certaines colonnes sont manquantes.")
        st.stop()

    with st.spinner("Nettoyage et validation des données..."):
        df = convertir_types(df)
        df = nettoyer_donnees(df)
        if not valider_donnees(df):
            st.error("Les données contenues dans ce fichier ne sont pas valides.")
            st.stop()

    df         = calculer_revenu(df)
    stats      = get_stats(df)
    produits   = analyser_par_produit(df)
    produits   = ajouter_parts(produits)
    par_jour   = analyser_par_jour(df)
    par_mois   = analyser_par_mois(df)
    champion   = get_produit_champion(produits)
    meilleur_j = get_meilleur_jour(par_jour)

    st.markdown(
        carte_alerte(f"Fichier « {fichier.name} » importé — {len(df)} lignes traitées.", "ok"),
        unsafe_allow_html=True
    )

    # ── Indicateurs clés ────────────────────────────────────
    st.markdown('<div class="eyebrow">Indicateurs clés</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    col1.markdown(carte_kpi("Revenu total", f"{stats['revenu_total']:,.0f} HTG"), unsafe_allow_html=True)
    col2.markdown(carte_kpi("Revenu moyen / vente", f"{stats['revenu_moyen']:,.0f} HTG"), unsafe_allow_html=True)
    col3.markdown(carte_kpi("Transactions", f"{stats['nb_transactions']}"), unsafe_allow_html=True)
    col4.markdown(carte_kpi("Produit dominant", champion), unsafe_allow_html=True)

    col5, col6, col7, col8 = st.columns(4)
    col5.markdown(carte_kpi("Revenu max / vente", f"{stats['revenu_max']:,.0f} HTG"), unsafe_allow_html=True)
    col6.markdown(carte_kpi("Quantité totale", f"{stats['qte_totale']}"), unsafe_allow_html=True)
    col7.markdown(carte_kpi("Meilleur jour", meilleur_j), unsafe_allow_html=True)
    col8.markdown(carte_kpi("Produits distincts", f"{len(produits)}"), unsafe_allow_html=True)

    # ── Analyse par produit ──────────────────────────────────
    st.markdown('<div class="eyebrow">Analyse par produit</div>', unsafe_allow_html=True)
    col_a, col_b = st.columns([3, 2])
    with col_a:
        st.dataframe(produits, use_container_width=True)
    with col_b:
        fig, ax = plt.subplots(figsize=(5, 4))
        ax.pie(produits["revenu_total"],
               labels=produits["produit"],
               autopct="%1.1f%%", startangle=140,
               colors=PALETTE_GRAPHIQUES,
               textprops={"fontsize": 9})
        ax.set_title("Répartition des parts de marché")
        st.pyplot(fig)
        plt.close()

    # ── Visualisations ────────────────────────────────────────
    st.markdown('<div class="eyebrow">Visualisations</div>', unsafe_allow_html=True)
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.bar(produits["produit"], produits["revenu_total"],
               color=ACCENT, edgecolor=INK, linewidth=0.5)
        ax.set_title("Revenu total par produit")
        ax.set_ylabel("Revenu (HTG)")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    with col_g2:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(par_mois["mois"], par_mois["revenu_total"],
                marker="o", color=ACCENT_2, linewidth=2)
        ax.set_title("Évolution mensuelle des ventes")
        ax.set_ylabel("Revenu (HTG)")
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    df_comp = df.copy()
    df_comp["mois"] = df_comp["date"].dt.to_period("M").astype(str)
    fig, ax = plt.subplots(figsize=(10, 5))
    for i, produit in enumerate(df_comp["produit"].unique()):
        data = (df_comp[df_comp["produit"] == produit]
                .groupby("mois")["revenu"].sum().reset_index())
        ax.plot(data["mois"], data["revenu"],
                marker="o", linewidth=2, label=produit,
                color=PALETTE_GRAPHIQUES[i % len(PALETTE_GRAPHIQUES)])
    ax.set_title("Évolution comparative des produits par mois")
    ax.set_ylabel("Revenu (HTG)")
    ax.legend(title="Produits", frameon=False)
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

    # ── Alertes automatiques ─────────────────────────────────
    st.markdown('<div class="eyebrow">Alertes automatiques</div>', unsafe_allow_html=True)
    alertes = verifier_alertes(df, produits, stats)

    if not alertes:
        st.markdown(carte_alerte("Aucune alerte détectée — les données sont dans la normale.", "ok"),
                     unsafe_allow_html=True)
    else:
        niveau = "attention" if len(alertes) <= 3 else "critique"
        for a in alertes:
            st.markdown(carte_alerte(a, niveau), unsafe_allow_html=True)

    # ── Rapport PDF ───────────────────────────────────────────
    st.markdown('<div class="eyebrow">Rapport</div>', unsafe_allow_html=True)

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
            label="Télécharger le rapport PDF",
            data=f,
            file_name=f"rapport_ventes_{fichier.name}.pdf",
            mime="application/pdf"
        )

    os.unlink(chemin_tmp)

else:
    st.markdown(
        carte_alerte("Importez un fichier CSV, Excel ou TXT ci-dessus pour démarrer l'analyse.", "attention"),
        unsafe_allow_html=True
    )