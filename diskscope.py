"""
DiskScope
---------
Petit logiciel qui affiche l'espace utilise par chaque dossier d'un disque,
sous forme d'arborescence, pour reperer ou l'espace est gaspille.

Lancement :  python diskscope.py
(Aucune dependance externe : utilise uniquement la bibliotheque standard.)
"""

import os
import sys
import string
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox


def chemin_ressource(nom):
    """Retourne le chemin d'une ressource, que l'on soit lance depuis les
    sources ou depuis l'executable PyInstaller (--onefile)."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, nom)


def format_taille(octets):
    """Convertit un nombre d'octets en texte lisible (Ko, Mo, Go, To)."""
    if octets < 1024:
        return f"{octets} o"
    for unite in ("Ko", "Mo", "Go", "To", "Po"):
        octets /= 1024.0
        if octets < 1024.0:
            return f"{octets:.1f} {unite}"
    return f"{octets:.1f} Eo"


def lister_disques():
    """Retourne la liste des lecteurs disponibles sous Windows (C:\\, D:\\ ...)."""
    disques = []
    for lettre in string.ascii_uppercase:
        chemin = f"{lettre}:\\"
        if os.path.exists(chemin):
            disques.append(chemin)
    return disques


class AnalyseurDisque(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DiskScope - Analyseur d'espace disque")
        self.geometry("820x600")
        self.minsize(560, 400)
        try:
            self.iconbitmap(chemin_ressource("diskscope.ico"))
        except Exception:
            pass

        # Cache : chemin -> taille totale en octets (calcule pendant le scan)
        self.tailles = {}
        # iid du noeud d'arbre -> chemin complet sur le disque
        self.node_path = {}
        # iid -> (chemin, taille) pour les noeuds a remplir paresseusement
        self.chemins = {}
        self.scan_en_cours = False
        self.annuler = False
        self.nb_scannes = 0
        self.dossier_courant = ""

        self._construire_interface()
        self._construire_menu_contextuel()

    # ------------------------------------------------------------------ UI
    def _construire_interface(self):
        barre = ttk.Frame(self, padding=8)
        barre.pack(fill="x")

        ttk.Label(barre, text="Disque :").pack(side="left")

        self.combo = ttk.Combobox(barre, values=lister_disques(),
                                   state="readonly", width=8)
        if self.combo["values"]:
            self.combo.current(0)
        self.combo.pack(side="left", padx=(4, 8))

        ttk.Button(barre, text="Parcourir...",
                   command=self._choisir_dossier).pack(side="left")

        self.btn_analyser = ttk.Button(barre, text="Analyser",
                                        command=self._lancer_analyse)
        self.btn_analyser.pack(side="left", padx=8)

        self.btn_annuler = ttk.Button(barre, text="Arreter",
                                      command=self._demander_annulation,
                                      state="disabled")
        self.btn_annuler.pack(side="left")

        # Arborescence
        cadre = ttk.Frame(self, padding=(8, 0, 8, 8))
        cadre.pack(fill="both", expand=True)

        colonnes = ("taille", "pourcent")
        self.arbre = ttk.Treeview(cadre, columns=colonnes, selectmode="browse")
        self.arbre.heading("#0", text="Dossier")
        self.arbre.heading("taille", text="Taille")
        self.arbre.heading("pourcent", text="% du parent")
        self.arbre.column("#0", width=460, anchor="w")
        self.arbre.column("taille", width=120, anchor="e")
        self.arbre.column("pourcent", width=110, anchor="e")

        defil = ttk.Scrollbar(cadre, orient="vertical",
                              command=self.arbre.yview)
        self.arbre.configure(yscrollcommand=defil.set)
        self.arbre.pack(side="left", fill="both", expand=True)
        defil.pack(side="right", fill="y")

        self.arbre.bind("<<TreeviewOpen>>", self._sur_ouverture)
        # Clic droit (Windows/Linux : Button-3)
        self.arbre.bind("<Button-3>", self._menu_clic_droit)

        # Barre de statut
        bas = ttk.Frame(self)
        bas.pack(fill="x", side="bottom")

        self.statut = ttk.Label(bas, text="Pret.", relief="sunken",
                                anchor="w", padding=4)
        self.statut.pack(side="left", fill="x", expand=True)

        self.progression = ttk.Progressbar(bas, mode="indeterminate",
                                            length=200)
        self.progression.pack(side="right", padx=4, pady=2)

    def _construire_menu_contextuel(self):
        self.menu = tk.Menu(self, tearoff=0)
        self.menu.add_command(label="Ouvrir le dossier",
                              command=self._ouvrir_dossier_selection)
        self.menu.add_command(label="Copier le chemin",
                              command=self._copier_chemin)

    # ------------------------------------------------------- actions UI
    def _choisir_dossier(self):
        dossier = filedialog.askdirectory(title="Choisir un dossier a analyser")
        if dossier:
            valeurs = list(self.combo["values"])
            if dossier not in valeurs:
                valeurs.append(dossier)
                self.combo["values"] = valeurs
            self.combo.set(dossier)

    def _demander_annulation(self):
        self.annuler = True
        self.statut.config(text="Arret demande...")

    def _lancer_analyse(self):
        if self.scan_en_cours:
            return
        racine = self.combo.get()
        if not racine or not os.path.isdir(racine):
            messagebox.showwarning("Attention",
                                   "Selectionne un disque ou un dossier valide.")
            return

        self.arbre.delete(*self.arbre.get_children())
        self.tailles.clear()
        self.node_path.clear()
        self.chemins.clear()
        self.annuler = False
        self.scan_en_cours = True
        self.nb_scannes = 0
        self.dossier_courant = racine
        self.btn_analyser.config(state="disabled")
        self.btn_annuler.config(state="normal")
        self.statut.config(text=f"Analyse de {racine} en cours...")
        self.progression.start(12)
        self._maj_progression()

        threading.Thread(target=self._scanner, args=(racine,),
                         daemon=True).start()

    def _maj_progression(self):
        """Rafraichit le compteur pendant le scan (thread principal)."""
        if not self.scan_en_cours:
            return
        courant = self.dossier_courant
        if len(courant) > 60:
            courant = "..." + courant[-57:]
        self.statut.config(
            text=f"Analyse... {self.nb_scannes} dossiers parcourus  |  {courant}")
        self.after(200, self._maj_progression)

    # ----------------------------------------------------- scan (thread)
    def _taille_dossier(self, chemin):
        """Calcule recursivement la taille d'un dossier et remplit le cache."""
        if self.annuler:
            return 0
        self.nb_scannes += 1
        self.dossier_courant = chemin
        total = 0
        try:
            with os.scandir(chemin) as it:
                for entree in it:
                    if self.annuler:
                        break
                    try:
                        if entree.is_symlink():
                            continue
                        if entree.is_dir(follow_symlinks=False):
                            total += self._taille_dossier(entree.path)
                        else:
                            total += entree.stat(follow_symlinks=False).st_size
                    except (OSError, PermissionError):
                        continue
        except (OSError, PermissionError):
            pass
        self.tailles[os.path.normpath(chemin)] = total
        return total

    def _scanner(self, racine):
        self._taille_dossier(racine)
        # Retour sur le thread principal pour mettre a jour l'interface
        self.after(0, self._scan_termine, racine)

    def _scan_termine(self, racine):
        self.scan_en_cours = False
        self.progression.stop()
        self.btn_analyser.config(state="normal")
        self.btn_annuler.config(state="disabled")

        if self.annuler:
            self.statut.config(
                text=f"Analyse interrompue ({self.nb_scannes} dossiers).")
            return

        racine_norm = os.path.normpath(racine)
        total = self.tailles.get(racine_norm, 0)
        noeud = self.arbre.insert(
            "", "end", text=racine,
            values=(format_taille(total), "100 %"),
            open=True)
        self.node_path[noeud] = racine_norm
        self._remplir_enfants(noeud, racine_norm, total)
        self.statut.config(
            text=f"Termine. Total : {format_taille(total)}  "
                 f"({self.nb_scannes} dossiers)")

    # ------------------------------------------------ remplissage arbre
    def _remplir_enfants(self, noeud, chemin, taille_parent):
        """Insere les sous-dossiers tries par taille decroissante."""
        sous_dossiers = []
        try:
            with os.scandir(chemin) as it:
                for entree in it:
                    try:
                        if entree.is_dir(follow_symlinks=False) \
                                and not entree.is_symlink():
                            cp = os.path.normpath(entree.path)
                            sous_dossiers.append((cp, self.tailles.get(cp, 0)))
                    except (OSError, PermissionError):
                        continue
        except (OSError, PermissionError):
            pass

        sous_dossiers.sort(key=lambda x: x[1], reverse=True)

        for cp, taille in sous_dossiers:
            pourcent = f"{(taille / taille_parent * 100):.1f} %" \
                if taille_parent else "-"
            nom = os.path.basename(cp) or cp
            enfant = self.arbre.insert(
                noeud, "end", text=nom,
                values=(format_taille(taille), pourcent))
            self.node_path[enfant] = cp
            # Marqueur pour activer l'expansion paresseuse
            if self._a_des_sous_dossiers(cp):
                self.arbre.insert(enfant, "end", text="...")
                self.arbre.item(enfant, tags=("a_remplir",))
                self.chemins[enfant] = (cp, taille)

    def _a_des_sous_dossiers(self, chemin):
        try:
            with os.scandir(chemin) as it:
                for entree in it:
                    try:
                        if entree.is_dir(follow_symlinks=False) \
                                and not entree.is_symlink():
                            return True
                    except (OSError, PermissionError):
                        continue
        except (OSError, PermissionError):
            pass
        return False

    def _sur_ouverture(self, _event):
        noeud = self.arbre.focus()
        if "a_remplir" not in self.arbre.item(noeud, "tags"):
            return
        # Retirer le marqueur "..." et remplir reellement
        self.arbre.delete(*self.arbre.get_children(noeud))
        self.arbre.item(noeud, tags=())
        chemin, taille = self.chemins.get(noeud, (None, 0))
        if chemin:
            self._remplir_enfants(noeud, chemin, taille)

    # ----------------------------------------------- clic droit / ouverture
    def _menu_clic_droit(self, event):
        noeud = self.arbre.identify_row(event.y)
        if not noeud:
            return
        self.arbre.selection_set(noeud)
        self.arbre.focus(noeud)
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def _chemin_selection(self):
        noeud = self.arbre.focus()
        return self.node_path.get(noeud)

    def _ouvrir_dossier_selection(self, _event=None):
        chemin = self._chemin_selection()
        if not chemin:
            return
        if not os.path.isdir(chemin):
            messagebox.showwarning("Introuvable",
                                   "Ce dossier n'existe plus.")
            return
        try:
            os.startfile(chemin)  # Windows
        except AttributeError:
            import subprocess
            subprocess.Popen(["xdg-open", chemin])  # Linux / autre
        except OSError as e:
            messagebox.showerror("Erreur",
                                 f"Impossible d'ouvrir le dossier :\n{e}")

    def _copier_chemin(self):
        chemin = self._chemin_selection()
        if chemin:
            self.clipboard_clear()
            self.clipboard_append(chemin)
            self.statut.config(text=f"Chemin copie : {chemin}")


if __name__ == "__main__":
    AnalyseurDisque().mainloop()
