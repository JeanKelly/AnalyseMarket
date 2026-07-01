# =============================================================
# FICHIER : app.py
# AUTEUR  : Jean-Kelly
# PROJET  : Analyse des Ventes — Université Inuka
# VERSION : 3.0 — Interface graphique tkinter + Alertes + Scroll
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
    graphique_barres, graphique_camembert, graphique_lignes,
    graphique_comparatif, graphique_barres_empilees
)
from modules.rapport import (
    entete_rapport, generer_rapport, pied_rapport, exporter_pdf
)
from modules.alertes import verifier_alertes, afficher_alertes, exporter_alertes

# ── Couleurs ──────────────────────────────────────────────
BG        = "#F5F5F5"
BLUE      = "#1565C0"
BLUE_DARK = "#0D47A1"
GREEN     = "#2E7D32"
WHITE     = "#FFFFFF"
GREY      = "#EEEEEE"
TEXT      = "#212121"
ORANGE    = "#E65100"
RED       = "#C62828"


class AnalyseApp:
    def __init__(self, root):
        self.root           = root
        self.chemin_fichier = None
        self.pdf_path       = None
        self.nb_alertes     = 0

        self._setup_window()
        self._build_scrollable_frame()
        self._build_ui()

    # ── Fenèt prensipal ───────────────────────────────────
    def _setup_window(self):
        self.root.title("Analyse des Ventes — Université Inuka")
        self.root.geometry("560x650")
        self.root.minsize(480, 400)
        self.root.configure(bg=BG)

    # ── Kreye zòn ak scroll ────────────────────────────────
    def _build_scrollable_frame(self):
        container = tk.Frame(self.root, bg=BG)
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(container, bg=BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical",
                                  command=self.canvas.yview)
        self.scroll_frame = tk.Frame(self.canvas, bg=BG)

        self.scroll_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)

        def _on_canvas_resize(event):
            self.canvas.itemconfig(self.canvas_window, width=event.width)
        self.canvas.bind("<Configure>", _on_canvas_resize)

    # ── Construction de l'interface ────────────────────────
    def _build_ui(self):
        parent = self.scroll_frame

        # Antèt
        header = tk.Frame(parent, bg=BLUE, height=80)
        header.pack(fill="x")
        tk.Label(header, text="ANALYSE DES VENTES",
                 font=("Helvetica", 18, "bold"),
                 fg=WHITE, bg=BLUE).pack(pady=8)
        tk.Label(header, text="Groupe Innovators — Université Inuka",
                 font=("Helvetica", 10),
                 fg="#BBDEFB", bg=BLUE).pack()

        # Seksyon chwazi fichier
        frame_fichier = tk.LabelFrame(parent, text="  Fichier de données  ",
                                       font=("Helvetica", 10, "bold"),
                                       bg=BG, fg=BLUE, padx=15, pady=10)
        frame_fichier.pack(fill="x", padx=20, pady=15)

        tk.Button(frame_fichier, text="Choisir votre Fichier",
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
        tk.Button(parent, text="▶   ANALYSER",
                  font=("Helvetica", 13, "bold"),
                  bg=GREEN, fg=WHITE, activebackground="#1B5E20",
                  cursor="hand2", relief="flat", padx=20, pady=12,
                  command=self._lanse_analyse).pack(pady=5)

        # Barre statut
        self.lbl_statut = tk.Label(parent, text="",
                                    font=("Helvetica", 9, "italic"),
                                    fg=BLUE, bg=BG)
        self.lbl_statut.pack()

        # Seksyon rezilta
        frame_result = tk.LabelFrame(parent, text="  Résultats  ",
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

        # Seksyon bouton yo
        frame_boutons = tk.Frame(parent, bg=BG)
        frame_boutons.pack(pady=(10, 25))

        # Bouton PDF
        self.btn_pdf = tk.Button(frame_boutons, text="📄  Rapport PDF",
                                  font=("Helvetica", 11, "bold"),
                                  bg=ORANGE, fg=WHITE,
                                  activebackground="#BF360C",
                                  cursor="hand2", relief="flat",
                                  padx=15, pady=10,
                                  command=self._ouvri_pdf,
                                  state="disabled")
        self.btn_pdf.pack(side="left", padx=8)

        # Bouton Alèt
        self.btn_alerte = tk.Button(frame_boutons, text="⚠  Wè Alèt yo",
                                     font=("Helvetica", 11, "bold"),
                                     bg="#F57F17", fg=WHITE,
                                     activebackground="#E65100",
                                     cursor="hand2", relief="flat",
                                     padx=15, pady=10,
                                     command=self._ouvri_alertes,
                                     state="disabled")
        self.btn_alerte.pack(side="left", padx=8)

    # ── Aksyon: Chwazi fichier ────────────────────────────
    def _chwazi_fichier(self):
        chemin = filedialog.askopenfilename(
            title="Choisir votre fichier",
            filetypes=[
                ("Les Fichier supporte", "*.csv *.txt *.xlsx *.xls"),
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
            messagebox.showerror("Erè", "Données invalide!")
            self._statut("")
            return

        self._statut("Kalkil...")
        df       = calculer_revenu(df)
        stats    = get_stats(df)
        produits = analyser_par_produit(df)
        produits = ajouter_parts(produits)
        par_jour = analyser_par_jour(df)
        par_mois = analyser_par_mois(df)
        champion = get_produit_champion(produits)
        meilleur = get_meilleur_jour(par_jour)

        self._statut("Creer les graphique...")
        graphique_barres(produits)
        graphique_camembert(produits)
        graphique_lignes(par_mois)
        graphique_comparatif(df)
        graphique_barres_empilees(df)

        self._statut("Generer le raport PDF...")
        exporter_pdf(stats, champion, meilleur, produits, par_mois)
        self.pdf_path = "outputs/rapport_ventes.pdf"

        self._statut("Verifier les alerte yo...")
        alertes = verifier_alertes(df, produits, stats)
        afficher_alertes(alertes)
        exporter_alertes(alertes)
        self.nb_alertes = len(alertes)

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
        self.btn_alerte.config(state="normal")

        if self.nb_alertes == 0:
            self.lbl_statut.config(
                text="✔ Analiz konplè — Okenn alèt!",
                fg=GREEN)
        elif self.nb_alertes <= 3:
            self.lbl_statut.config(
                text=f"✔ Analiz konplè! ⚠ {self.nb_alertes} alèt(s) — atansyon",
                fg=ORANGE)
        else:
            self.lbl_statut.config(
                text=f"✔ Analiz konplè! 🔴 {self.nb_alertes} alèt(s) — kritik!",
                fg=RED)

    # ── Ouvri PDF ─────────────────────────────────────────
    def _ouvri_pdf(self):
        if self.pdf_path and os.path.exists(self.pdf_path):
            os.startfile(self.pdf_path)

    # ── Ouvri Alèt yo ────────────────────────────────────
    def _ouvri_alertes(self):
        chemin = "outputs/alertes.txt"
        if os.path.exists(chemin):
            os.startfile(chemin)

    # ── Statut mesaj ──────────────────────────────────────
    def _statut(self, msg):
        self.root.after(0, lambda: self.lbl_statut.config(text=msg, fg=BLUE))


# ── Lanse aplikasyon an ───────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = AnalyseApp(root)
    root.mainloop()