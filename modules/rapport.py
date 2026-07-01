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
    """Affiche l'en-tete du rapport avec date/heure."""
    maintenant = datetime.now()
    date_str = maintenant.strftime("%d/%m/%Y a %H:%M")
    print("\n" + "*" * 45)
    print("  Analyse des Ventes — Petit Commerce")
    print(f"  Genere le : {date_str}")
    print("*" * 45 + "\n")


def pied_rapport():
    """Affiche le pied de rapport."""
    print("\n" + "=" * 45)
    print("  Graphiques sauvegardes dans outputs/")
    print("  Groupe Innovators — Universite Inuka")
    print("=" * 45 + "\n")

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
import os


def exporter_pdf(stats, champion, meilleur_jour, produits_df, par_mois_df):
    """
    Génère un rapport PDF complet dans outputs/rapport_ventes.pdf

    Paramètres:
        stats        (dict)      : statistiques globales
        champion     (str)       : produit le plus rentable
        meilleur_jour(str)       : meilleur jour de la semaine
        produits_df  (DataFrame) : analyse par produit
        par_mois_df  (DataFrame) : analyse par mois
    """
    os.makedirs("outputs", exist_ok=True)
    chemin_pdf = "outputs/rapport_ventes.pdf"

    doc = SimpleDocTemplate(
        chemin_pdf, pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )
    styles = getSampleStyleSheet()
    story  = []

    BLUE  = colors.HexColor("#1565C0")
    GREEN = colors.HexColor("#2E7D32")

    # ── Antèt ──────────────────────────────────────
    titre_style = ParagraphStyle("T", fontSize=20,
                                  textColor=colors.white,
                                  fontName="Helvetica-Bold",
                                  alignment=1)
    sub_style   = ParagraphStyle("S", fontSize=11,
                                  textColor=colors.white,
                                  fontName="Helvetica",
                                  alignment=1)
    entete_data = [
        [Paragraph("RAPPORT — ANALYSE DES VENTES", titre_style)],
        [Paragraph(f"Généré le : {datetime.now().strftime('%d/%m/%Y à %H:%M')}", sub_style)],
        [Paragraph("Groupe Innovators — Université Inuka", sub_style)],
    ]
    entete_table = Table(entete_data, colWidths=[17*cm])
    entete_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), BLUE),
        ("TOPPADDING",    (0,0), (-1,-1), 10),
        ("BOTTOMPADDING", (0,0), (-1,-1), 10),
    ]))
    story.append(entete_table)
    story.append(Spacer(1, 20))

    # ── Statistiques globales ───────────────────────
    story.append(Paragraph("<b>Statistiques Globales</b>",
                           styles["Heading2"]))
    stats_data = [
        ["Indicateur",        "Valeur"],
        ["Revenu total",      f"{stats['revenu_total']:,.2f} HTG"],
        ["Revenu moyen/vte",  f"{stats['revenu_moyen']:,.2f} HTG"],
        ["Revenu max/vte",    f"{stats['revenu_max']:,.2f} HTG"],
        ["Nb transactions",   str(stats['nb_transactions'])],
        ["Qté totale vendue", str(stats['qte_totale'])],
        ["Produit champion",  champion],
        ["Meilleur jour",     meilleur_jour],
    ]
    t = Table(stats_data, colWidths=[9*cm, 8*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",     (0,0), (-1,0), BLUE),
        ("TEXTCOLOR",      (0,0), (-1,0), colors.white),
        ("FONTNAME",       (0,0), (-1,0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1),
         [colors.HexColor("#E3F2FD"), colors.white]),
        ("GRID",           (0,0), (-1,-1), 0.5, colors.grey),
        ("TOPPADDING",     (0,0), (-1,-1), 8),
        ("BOTTOMPADDING",  (0,0), (-1,-1), 8),
        ("ALIGN",          (1,0), (1,-1), "CENTER"),
    ]))
    story.append(t)
    story.append(Spacer(1, 20))

    # ── Analiz pa pwodui ───────────────────────────
    story.append(Paragraph("<b>Analyse par Produit</b>",
                           styles["Heading2"]))
    prod_data = [["Produit", "Revenu Total (HTG)", "Part (%)"]]
    for _, row in produits_df.iterrows():
        prod_data.append([
            row["produit"],
            f"{row['revenu_total']:,.2f}",
            f"{row['part_pct']:.2f}%",
        ])
    t2 = Table(prod_data, colWidths=[6*cm, 6*cm, 5*cm])
    t2.setStyle(TableStyle([
        ("BACKGROUND",     (0,0), (-1,0), GREEN),
        ("TEXTCOLOR",      (0,0), (-1,0), colors.white),
        ("FONTNAME",       (0,0), (-1,0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1),
         [colors.HexColor("#E8F5E9"), colors.white]),
        ("GRID",           (0,0), (-1,-1), 0.5, colors.grey),
        ("TOPPADDING",     (0,0), (-1,-1), 8),
        ("BOTTOMPADDING",  (0,0), (-1,-1), 8),
        ("ALIGN",          (1,0), (-1,-1), "CENTER"),
    ]))
    story.append(t2)
    story.append(Spacer(1, 20))

    # ── Grafik yo ──────────────────────────────────
    story.append(Paragraph("<b>Graphiques</b>", styles["Heading2"]))
    for img_path, legende in [
        ("outputs/barres_produits.png", "Revenu total par produit"),
        ("outputs/camembert_produits.png", "Parts de marché par produit"),
        ("outputs/lignes_mensuelles.png", "Évolution mensuelle des ventes"),
        ("outputs/comparatif_produits.png", "Évolution comparative des produits"),
        ("outputs/barres_empilees.png", "Contribution des produits par mois"),
    ]:
        if os.path.exists(img_path):
            story.append(Paragraph(legende, styles["Italic"]))
            story.append(Image(img_path, width=15*cm, height=8*cm))
            story.append(Spacer(1, 12))

    doc.build(story)
    print(f"  ✔ Rapport PDF sauvegardé : outputs/rapport_ventes.pdf")