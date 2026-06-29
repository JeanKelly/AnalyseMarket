# =============================================================
# FICHIER : app.py
# AUTEUR  : Jean-Kelly
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 1.0 — Interface graphique tkinter
# =============================================================

import tkinter as tk
from tkinter import filedialog, messagebox
import threading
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
    graphique_barres, graphique_camembert, graphique_lignes
)
from modules.rapport import (
    entete_rapport, generer_rapport, pied_rapport, exporter_pdf
)

# ── Couleurs ──────────────────────────────────────────────
BG        = "#F5F5F5"
BLUE      = "#1565C0"
BLUE_DARK = "#0D47A1"
GREEN     = "#2E7D32"
WHITE     = "#FFFFFF"
GREY      = "#EEEEEE"
TEXT      = "#212121"


class AnalyseApp:
    def __init__(self, root):
        self.root  = root
        self.chemin_fichier = None
        self.pdf_path       = None

        self._setup_window()
        self._build_ui()

    # ── Fenèt prensipal ───────────────────────────────────
    def _setup_window(self):
        self.root.title("Analyse des Ventes — Université Inuka")
        self.root.geometry("520x620")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)

    # ── Konstri entèfas la ────────────────────────────────
    def _build_ui(self):
        # Antèt
        header = tk.Frame(self.root, bg=BLUE, height=80)
        header.pack(fill="x")
        tk.Label(header, text="ANALYSE DES VENTES",
                 font=("Helvetica", 18, "bold"),
                 fg=WHITE, bg=BLUE).pack(pady=8)
        tk.Label(header, text="Groupe Innovators — Université Inuka",
                 font=("Helvetica", 10),
                 fg="#BBDEFB", bg=BLUE).pack()

        # Seksyon chwazi fichier
        frame_fichier = tk.LabelFrame(self.root, text="  Fichier de données  ",
                                       font=("Helvetica", 10, "bold"),
                                       bg=BG, fg=BLUE, padx=15, pady=10)
        frame_fichier.pack(fill="x", padx=20, pady=15)

        tk.Button(frame_fichier, text="📂  Chwazi Fichier",
                  font=("Helvetica", 11, "bold"),
                  bg=BLUE, fg=WHITE, activebackground=BLUE_DARK,
                  cursor="hand2", relief="flat", padx=15, pady=8,
                  command=self._chwazi_fichier).pack()

        self.lbl_fichier = tk.Label(frame_fichier,
                                     text="Okenn fichier chwazi",
                                     font=("Helvetica", 9),
                                     fg="#757575", bg=BG)
        self.lbl_fichier.pack(pady=6)

        # Bouton analyser
        tk.Button(self.root, text="▶   ANALYSER",
                  font=("Helvetica", 13, "bold"),
                  bg=GREEN, fg=WHITE, activebackground="#1B5E20",
                  cursor="hand2", relief="flat", padx=20, pady=12,
                  command=self._lanse_analyse).pack(pady=5)

        # Barre pwogresyon (tèks)
        self.lbl_statut = tk.Label(self.root, text="",
                                    font=("Helvetica", 9, "italic"),
                                    fg="#1565C0", bg=BG)
        self.lbl_statut.pack()

        # Seksyon rezilta
        frame_result = tk.LabelFrame(self.root, text="  Résultats  ",
                                      font=("Helvetica", 10, "bold"),
                                      bg=BG, fg=BLUE, padx=15, pady=10)
        frame_result.pack(fill="x", padx=20, pady=10)

        self.resultats = {}
        champs = [
            ("revenu_total",  "Revenu total"),
            ("revenu_moyen",  "Revenu moyen/vte"),
            ("revenu_max",    "Revenu max/vte"),
            ("nb_trans",      "Nb transactions"),
            ("qte_totale",    "Qté totale vendue"),
            ("champion",      "Produit champion"),
            ("meilleur_jour", "Meilleur jour"),
        ]
        for key, label in champs:
            row = tk.Frame(frame_result, bg=GREY)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label, font=("Helvetica", 10),
                     fg=TEXT, bg=GREY, width=20,
                     anchor="w").pack(side="left", padx=8, pady=5)
            lbl = tk.Label(row, text="—",
                           font=("Helvetica", 10, "bold"),
                           fg=BLUE, bg=GREY)
            lbl.pack(side="right", padx=8)
            self.resultats[key] = lbl

        # Bouton PDF
        self.btn_pdf = tk.Button(self.root, text="📄  Ouvri Rapport PDF",
                                  font=("Helvetica", 11, "bold"),
                                  bg="#E65100", fg=WHITE,
                                  activebackground="#BF360C",
                                  cursor="hand2", relief="flat",
                                  padx=15, pady=10,
                                  command=self._ouvri_pdf,
                                  state="disabled")
        self.btn_pdf.pack(pady=12)

    # ── Aksyon: Chwazi fichier ────────────────────────────
    def _chwazi_fichier(self):
        chemin = filedialog.askopenfilename(
            title="Chwazi fichier ventes ou a",
            filetypes=[
                ("Tout fichier sipòte", "*.csv *.txt *.xlsx *.xls"),
                ("CSV files",   "*.csv"),
                ("Excel files", "*.xlsx *.xls"),
                ("Text files",  "*.txt"),
            ]
        )
        if chemin:
            self.chemin_fichier = chemin
            nom = os.path.basename(chemin)
            self.lbl_fichier.config(text=f"✔  {nom}", fg=GREEN)

    # ── Aksyon: Lanse analiz ──────────────────────────────
    def _lanse_analyse(self):
        if not self.chemin_fichier:
            messagebox.showwarning("Atansyon",
                "Chwazi yon fichier done anvan ou klike Analyser!")
            return
        # Kouri analiz nan yon thread separe pou pa bloke UI a
        threading.Thread(target=self._analyser, daemon=True).start()

    def _analyser(self):
        self._statut("Chajman done yo...")

        df = charger_donnees(self.chemin_fichier)
        if df is None:
            messagebox.showerror("Erè", "Fichier invalide oswa kolòn manke!")
            self._statut("")
            return

        self._statut("Nettoyaj ak validasyon...")
        df = convertir_types(df)
        df = nettoyer_donnees(df)
        if not valider_donnees(df):
            messagebox.showerror("Erè", "Done yo invalide!")
            self._statut("")
            return

        self._statut("Kalkil...")
        df       = calculer_revenu(df)
        stats    = get_stats(df)
        produits = analyser_par_produit(df)
        produits = ajouter_parts(produits)
        par_jour = analyser_par_jour(df)
        par_mois = analyser_par_mois(df)
        champion  = get_produit_champion(produits)
        meilleur  = get_meilleur_jour(par_jour)

        self._statut("Kreye grafik yo...")
        graphique_barres(produits)
        graphique_camembert(produits)
        graphique_lignes(par_mois)

        self._statut("Jenere rapò PDF...")
        exporter_pdf(stats, champion, meilleur, produits, par_mois)
        self.pdf_path = "outputs/rapport_ventes.pdf"

        # Mete ajou UI a
        self.root.after(0, lambda: self._afficher_resultats(
            stats, champion, meilleur))

    # ── Mete ajou rezilta yo ─────────────────────────────
    def _afficher_resultats(self, stats, champion, meilleur):
        self.resultats["revenu_total"].config(
            text=f"{stats['revenu_total']:,.2f} HTG")
        self.resultats["revenu_moyen"].config(
            text=f"{stats['revenu_moyen']:,.2f} HTG")
        self.resultats["revenu_max"].config(
            text=f"{stats['revenu_max']:,.2f} HTG")
        self.resultats["nb_trans"].config(
            text=str(stats['nb_transactions']))
        self.resultats["qte_totale"].config(
            text=str(stats['qte_totale']))
        self.resultats["champion"].config(text=champion)
        self.resultats["meilleur_jour"].config(text=meilleur)

        self.btn_pdf.config(state="normal")
        self._statut("✔ Analiz konplè!")

    # ── Ouvri PDF ─────────────────────────────────────────
    def _ouvri_pdf(self):
        if self.pdf_path and os.path.exists(self.pdf_path):
            os.startfile(self.pdf_path)

    # ── Statut mesaj ──────────────────────────────────────
    def _statut(self, msg):
        self.root.after(0, lambda: self.lbl_statut.config(text=msg))


# ── Lanse aplikasyon an ───────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = AnalyseApp(root)
    root.mainloop()