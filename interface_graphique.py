# ============================================================
# Interface graphique : voir le mariage stable pas à pas
# ============================================================
#
# Une fenêtre Tkinter (bibliothèque standard, rien à installer) qui montre
# ce qui se passe pendant l'algorithme :
#   - à gauche les étudiants, à droite les établissements
#   - à chaque étape : qui propose, à qui, et si c'est accepté ou refusé
#   - les traits bleus = les affectations provisoires du moment
#   - à la fin : stabilité (paires bloquantes ?) + satisfaction
#
# Jeux de données : ceux de tests_jeux_de_donnees.py, ou des préférences
# aléatoires (generer_preferences de la partie 1) avec n et une graine.
#
# On ne modifie pas les fichiers du groupe. La fonction etapes_mariage_stable()
# ci-dessous refait EXACTEMENT la même boucle que mariage_stable()
# (algomariagestable.py), mais en s'arrêtant après chaque proposition pour
# qu'on puisse la dessiner. À la fin on vérifie que le résultat est le même
# que celui de mariage_stable().
#
# Lancer :  python3 interface_graphique.py
# ============================================================

import io
import contextlib
import tkinter as tk
from tkinter import ttk

with contextlib.redirect_stdout(io.StringIO()):     # cache les print de debug
    from algomariagestable import mariage_stable, plus_prefere

from partie1_generation_preferences import generer_preferences
from satisfaction import mesurer, qui_est_mieux_servi
from tests_jeux_de_donnees import (jeux_faits_main, vers_format_algo,
                                   vers_affect, paires_bloquantes)


# ============================================================
# 1. L'ALGORITHME ETAPE PAR ETAPE
# ============================================================

def etapes_mariage_stable(etudiants, etablissement):
    """Même boucle que mariage_stable(), mais avec un 'yield' après chaque
    proposition. Chaque étape est un dictionnaire qui décrit ce qui s'est passé."""
    priorite = {}
    for i in etudiants:
        priorite[i] = 0
    liste_rejetee = list(etudiants.keys())
    acceptes_temp = {p: [] for p in etablissement}

    while liste_rejetee:
        for i in liste_rejetee.copy():
            liste_pref = etudiants[i]["preferences"]
            if priorite[i] >= len(liste_pref):      # liste épuisée
                liste_rejetee.remove(i)
                yield {"type": "epuise", "etudiant": i, "etab": None, "autre": None,
                       "acceptes": acceptes_temp, "rejetes": liste_rejetee}
                continue
            p = liste_pref[priorite[i]]
            etabl = etablissement[p]
            if len(acceptes_temp[p]) < etabl["capacite"]:   # il reste de la place
                liste_rejetee.remove(i)
                acceptes_temp[p].append(i)
                yield {"type": "accepte", "etudiant": i, "etab": p, "autre": None,
                       "acceptes": acceptes_temp, "rejetes": liste_rejetee}
            else:                                           # établissement plein
                moins_pref = max(acceptes_temp[p], key=etabl["preferences"].index)
                with contextlib.redirect_stdout(io.StringIO()):
                    gagne = plus_prefere(i, moins_pref, etabl["preferences"])
                if gagne:
                    liste_rejetee.append(moins_pref)
                    liste_rejetee.remove(i)
                    acceptes_temp[p].remove(moins_pref)
                    acceptes_temp[p].append(i)
                    yield {"type": "remplace", "etudiant": i, "etab": p, "autre": moins_pref,
                           "acceptes": acceptes_temp, "rejetes": liste_rejetee}
                else:
                    priorite[i] += 1
                    yield {"type": "refuse", "etudiant": i, "etab": p, "autre": moins_pref,
                           "acceptes": acceptes_temp, "rejetes": liste_rejetee}


def texte_etape(num, e):
    """Phrase en français qui décrit une étape."""
    debut = "Étape " + str(num) + " : "
    if e["type"] == "epuise":
        return debut + e["etudiant"] + " a essayé toute sa liste -> reste sans affectation."
    if e["type"] == "accepte":
        return debut + e["etudiant"] + " propose à " + e["etab"] + " -> accepté (place libre)."
    if e["type"] == "remplace":
        return (debut + e["etudiant"] + " propose à " + e["etab"] + " -> accepté, "
                + e["etab"] + " le préfère à " + e["autre"] + " qui est rejeté.")
    return (debut + e["etudiant"] + " propose à " + e["etab"] + " -> refusé ("
            + e["etab"] + " préfère garder " + e["autre"] + ").")


# ============================================================
# 2. LA FENETRE
# ============================================================

COULEUR_LIBRE = "#f4a261"      # étudiant en attente (dans liste_rejetee)
COULEUR_AFFECTE = "#5b8def"    # étudiant affecté provisoirement
COULEUR_EPUISE = "#b0b0b0"     # étudiant sans affectation à la fin
COULEUR_ETAB = "#e6d9f7"       # établissement avec des places libres (violet clair)
COULEUR_ETAB_PLEIN = "#b794e6" # établissement plein (violet plus foncé)
VERT = "#2a9d8f"
TEXTE = "#1d1d1d"              # couleur du texte : on la fixe nous-mêmes, sinon en
FOND = "white"                 # mode sombre (Mac) le texte devient blanc sur fond blanc
ROUGE = "#e63946"

ALEATOIRE = "Aléatoire (partie 1)"


class Interface:

    def __init__(self, fenetre):
        self.fenetre = fenetre
        fenetre.title("Mariage stable : algorithme pas à pas")
        fenetre.geometry("1150x720")

        self.jeux = {}
        for nom, pref_etu, pref_etab, capacites, _ in jeux_faits_main():
            self.jeux[nom] = (pref_etu, pref_etab, capacites)

        self.auto = False
        self.style_clair()
        self.construire_widgets()
        self.charger()

    # ---------- construction de la fenêtre ----------

    def style_clair(self):
        """Mêmes couleurs en mode clair et en mode sombre (Mac) : on choisit
        un thème ttk simple ("clam") et on fixe nous-mêmes fond et texte."""
        gris = "#ececec"
        self.fenetre.configure(bg=gris)
        style = ttk.Style(self.fenetre)
        style.theme_use("clam")
        style.configure(".", background=gris, foreground=TEXTE)
        style.configure("TButton", background="#dcdcdc", foreground=TEXTE)
        style.configure("TCombobox", fieldbackground=FOND, foreground=TEXTE)
        style.configure("TSpinbox", fieldbackground=FOND, foreground=TEXTE)
        style.map("TCombobox", fieldbackground=[("readonly", FOND)],
                  foreground=[("readonly", TEXTE)])

    def construire_widgets(self):
        haut = ttk.Frame(self.fenetre, padding=6)
        haut.pack(side="top", fill="x")

        ttk.Label(haut, text="Jeu de données :").pack(side="left")
        self.choix_jeu = ttk.Combobox(haut, state="readonly", width=34,
                                      values=[ALEATOIRE] + list(self.jeux))
        self.choix_jeu.current(0)
        self.choix_jeu.pack(side="left", padx=4)

        ttk.Label(haut, text="n =").pack(side="left", padx=(10, 0))
        self.var_n = tk.IntVar(value=6)
        ttk.Spinbox(haut, from_=1, to=20, width=4, textvariable=self.var_n).pack(side="left")
        ttk.Label(haut, text="graine =").pack(side="left", padx=(10, 0))
        self.var_graine = tk.IntVar(value=0)
        ttk.Spinbox(haut, from_=0, to=9999, width=6, textvariable=self.var_graine).pack(side="left")

        ttk.Button(haut, text="Charger", command=self.charger).pack(side="left", padx=10)

        # deuxième ligne : les boutons pour avancer
        haut = ttk.Frame(self.fenetre, padding=(6, 0, 6, 6))
        haut.pack(side="top", fill="x")
        ttk.Button(haut, text="Étape suivante ▶", command=self.etape_suivante).pack(side="left", padx=2)
        self.bouton_auto = ttk.Button(haut, text="Lecture auto ▶▶", command=self.basculer_auto)
        self.bouton_auto.pack(side="left", padx=2)
        ttk.Button(haut, text="Aller à la fin ⏭", command=self.tout_executer).pack(side="left", padx=2)
        # vitesse de la lecture auto : 1 = lent ... 10 = rapide
        ttk.Label(haut, text="vitesse :  lent").pack(side="left", padx=(14, 2))
        self.vitesse = tk.IntVar(value=5)
        tk.Scale(haut, from_=1, to=10, orient="horizontal", variable=self.vitesse,
                 length=140, showvalue=True, resolution=1,
                 bg="#e0e0e0", fg=TEXTE, troughcolor="#c8c8c8", highlightthickness=0).pack(side="left")
        ttk.Label(haut, text="rapide").pack(side="left", padx=2)

        # légende dessinée sur un Canvas (sur Mac, les couleurs des Label ne s'affichent pas toujours)
        self.legende = tk.Canvas(self.fenetre, height=48, bg=FOND, highlightthickness=0)
        self.legende.pack(side="bottom", fill="x")
        self.dessiner_legende()

        corps = ttk.Frame(self.fenetre)
        corps.pack(side="top", fill="both", expand=True)

        # Dessin (avec barre de défilement si beaucoup de monde)
        cadre_dessin = ttk.Frame(corps)
        cadre_dessin.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Canvas(cadre_dessin, bg=FOND, width=620, highlightthickness=0)
        defil = ttk.Scrollbar(cadre_dessin, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=defil.set)
        defil.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        # Panneau de droite : préférences + journal + bilan
        droite = ttk.Frame(corps, padding=6, width=480)
        droite.pack(side="right", fill="both")
        droite.pack_propagate(False)

        ttk.Label(droite, text="Préférences (en jaune : la proposition en cours)",
                  font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
        cadre_pref = ttk.Frame(droite)
        cadre_pref.pack(fill="x")
        self.texte_pref = tk.Text(cadre_pref, height=12, wrap="none", font=("Courier", 10), bg=FOND, fg=TEXTE, insertbackground=TEXTE, highlightthickness=0)
        defil_pref = ttk.Scrollbar(cadre_pref, orient="vertical", command=self.texte_pref.yview)
        self.texte_pref.configure(yscrollcommand=defil_pref.set)
        defil_pref.pack(side="right", fill="y")
        self.texte_pref.pack(side="left", fill="x", expand=True)
        self.texte_pref.tag_configure("titre", font=("Courier", 10, "bold"))
        self.texte_pref.tag_configure("active", background="#dbe7ff")
        self.texte_pref.tag_configure("cible", background="#ffe066", foreground=TEXTE,
                                      font=("Courier", 10, "bold"))

        ttk.Label(droite, text="Déroulement", font=("TkDefaultFont", 10, "bold")).pack(anchor="w", pady=(8, 0))
        self.journal = tk.Text(droite, height=8, wrap="word", bg=FOND, fg=TEXTE, insertbackground=TEXTE, highlightthickness=0)
        self.journal.pack(fill="both", expand=True)
        self.journal.tag_configure("accepte", foreground=VERT)
        self.journal.tag_configure("remplace", foreground=VERT)
        self.journal.tag_configure("refuse", foreground=ROUGE)
        self.journal.tag_configure("epuise", foreground="gray40")

        ttk.Label(droite, text="Bilan", font=("TkDefaultFont", 10, "bold")).pack(anchor="w", pady=(8, 0))
        self.bilan = tk.Text(droite, height=11, wrap="word", bg=FOND, fg=TEXTE, insertbackground=TEXTE, highlightthickness=0)
        self.bilan.pack(fill="x")

    def dessiner_legende(self):
        c = self.legende
        x, y = 10, 14
        c.create_text(x, y, text="Légende :", anchor="w", font=("TkDefaultFont", 10, "bold"), fill=TEXTE)
        x = 85
        for coul, txt in [(COULEUR_LIBRE, "étudiant en attente"),
                          (COULEUR_AFFECTE, "étudiant affecté (provisoire)"),
                          (COULEUR_EPUISE, "sans affectation")]:
            c.create_oval(x, y - 7, x + 14, y + 7, fill=coul, outline="black")
            t = c.create_text(x + 20, y, text=txt, anchor="w", fill=TEXTE)
            x = c.bbox(t)[2] + 22
        x, y = 85, 36
        for coul, txt in [(COULEUR_ETAB, "établissement avec places libres"),
                          (COULEUR_ETAB_PLEIN, "établissement plein")]:
            c.create_rectangle(x, y - 7, x + 22, y + 7, fill=coul, outline="#4a2c75")
            t = c.create_text(x + 28, y, text=txt, anchor="w", fill=TEXTE)
            x = c.bbox(t)[2] + 22
        for coul, tiret, txt in [(VERT, None, "proposition acceptée"),
                                 (ROUGE, (6, 4), "refusée / rejeté")]:
            c.create_line(x, y, x + 30, y, fill=coul, width=3, arrow="last", dash=tiret)
            t = c.create_text(x + 36, y, text=txt, anchor="w", fill=TEXTE)
            x = c.bbox(t)[2] + 22

    # ---------- chargement d'un jeu de données ----------

    def charger(self):
        self.auto = False
        self.bouton_auto.config(text="Lecture auto ▶▶")
        nom = self.choix_jeu.get()
        if nom == ALEATOIRE:
            try:
                n = max(1, min(20, int(self.var_n.get())))
                graine = int(self.var_graine.get())
            except (ValueError, tk.TclError):
                n, graine = 6, 0
            self.pref_etu, self.pref_etab = generer_preferences(n, seed=graine)
            capacites = None
            self.nom_jeu = "aléatoire n=" + str(n) + ", graine=" + str(graine)
        else:
            self.pref_etu, self.pref_etab, capacites = self.jeux[nom]
            self.nom_jeu = nom
        self.etudiants, self.etablissements = vers_format_algo(self.pref_etu, self.pref_etab, capacites)

        self.generateur = etapes_mariage_stable(self.etudiants, self.etablissements)
        self.num = 0
        self.fini = False
        self.derniere = None
        self.acceptes = {p: [] for p in self.etablissements}
        self.rejetes = list(self.etudiants)
        self.epuises = []

        self.journal.delete("1.0", "end")
        self.journal.insert("end", "Jeu : " + self.nom_jeu + "\n"
                            "Tous les étudiants sont en attente. Cliquez sur « Étape suivante ».\n")
        self.bilan.delete("1.0", "end")
        self.afficher_preferences(None)
        self.dessiner()

    # ---------- avancer dans l'algorithme ----------

    def etape_suivante(self):
        if self.fini:
            return False
        try:
            e = next(self.generateur)
        except StopIteration:
            self.terminer()
            return False
        self.num = self.num + 1
        self.derniere = e
        self.acceptes = {p: list(l) for p, l in e["acceptes"].items()}
        self.rejetes = list(e["rejetes"])
        if e["type"] == "epuise":
            self.epuises.append(e["etudiant"])
        self.journal.insert("end", texte_etape(self.num, e) + "\n", e["type"])
        self.journal.see("end")
        self.afficher_preferences(e)
        self.dessiner()
        return True

    def basculer_auto(self):
        self.auto = not self.auto
        self.bouton_auto.config(text="Pause ⏸" if self.auto else "Lecture auto ▶▶")
        if self.auto:
            self.boucle_auto()

    def boucle_auto(self):
        if not self.auto:
            return
        if self.etape_suivante():
            self.fenetre.after(self.delai(), self.boucle_auto)
        else:
            self.auto = False
            self.bouton_auto.config(text="Lecture auto ▶▶")

    def delai(self):
        """Temps entre deux étapes (en ms) : 1 -> 1,6 s, 5 -> 0,34 s, 10 -> 0,05 s.
        On relit le curseur à chaque étape, donc on peut le bouger pendant la lecture."""
        try:
            v = int(self.vitesse.get())
        except (ValueError, tk.TclError):
            v = 5
        v = max(1, min(10, v))
        return int(1600 * (50 / 1600) ** ((v - 1) / 9))

    def tout_executer(self):
        self.auto = False
        self.bouton_auto.config(text="Lecture auto ▶▶")
        while self.etape_suivante():
            pass

    def terminer(self):
        """Fin de l'algorithme : stabilité, comparaison avec mariage_stable(), satisfaction."""
        self.fini = True
        self.derniere = None
        self.dessiner()
        self.journal.insert("end", "Terminé : plus personne en attente.\n")
        self.journal.see("end")

        resultat = {p: list(l) for p, l in self.acceptes.items()}
        affect = vers_affect(resultat)
        bloq = paires_bloquantes(self.etudiants, self.etablissements, resultat)
        with contextlib.redirect_stdout(io.StringIO()):
            officiel = mariage_stable(self.etudiants, self.etablissements)

        b = self.bilan
        b.delete("1.0", "end")
        b.insert("end", "Nombre d'étapes : " + str(self.num) + "\n")
        if bloq:
            b.insert("end", "Stabilité : NON, paires bloquantes " + str(bloq) + "\n")
        else:
            b.insert("end", "Stabilité : OUI, aucune paire bloquante ✔\n")
        if vers_affect(officiel) == affect:
            b.insert("end", "Même résultat que mariage_stable() ✔\n")
        else:
            b.insert("end", "ATTENTION : différent de mariage_stable() !\n")
        if len(affect) < len(self.etudiants):
            sans = [e for e in self.etudiants if e not in affect]
            b.insert("end", "Sans affectation : " + ", ".join(sans) + "\n")
        if affect:
            m = mesurer(affect, self.pref_etu, self.pref_etab)
            for cote, nom in [("etudiants", "Étudiants"), ("etablissements", "Établissements")]:
                x = m[cote]
                b.insert("end", nom + " : satisfaction " + str(round(x["satisfaction_nash_pct"]))
                         + " %, 1er choix " + str(round(x["top1_pct"])) + " %, rang moyen "
                         + str(round(x["rang_moyen"], 2)) + ", pire rang " + str(x["pire_rang"]) + "\n")
            b.insert("end", "Les mieux servis : " + qui_est_mieux_servi(m) + "\n")

    # ---------- affichage ----------

    def afficher_preferences(self, e):
        """Affiche TOUTES les listes de préférences dès le chargement.
        Pendant l'algorithme : les lignes de l'étudiant qui propose et de
        l'établissement visé sont en bleu clair, et la cible est en jaune."""
        t = self.texte_pref
        t.delete("1.0", "end")
        i = p_vise = None
        cibles_etab = ()
        if e is not None:
            i = e["etudiant"]
            p_vise = e["etab"]
            cibles_etab = (i, e["autre"])
        t.insert("end", "Étudiants\n", "titre")
        for x in self.etudiants:
            self.ligne_pref(x, self.etudiants[x]["preferences"], x == i,
                            (p_vise,) if x == i else ())
        t.insert("end", "Établissements\n", "titre")
        for p in self.etablissements:
            nom = p + " (" + str(self.etablissements[p]["capacite"]) + ")"
            self.ligne_pref(nom, self.etablissements[p]["preferences"], p == p_vise,
                            cibles_etab if p == p_vise else ())
        # faire défiler pour que la ligne de l'étudiant qui propose soit visible
        if i is not None:
            debut = t.search(" " + i + " :", "1.0", stopindex="end")
            if debut:
                t.see(debut)

    def ligne_pref(self, nom, liste, active, cibles):
        t = self.texte_pref
        debut = t.index("end-1c")
        t.insert("end", " " + nom + " : ")
        for k, x in enumerate(liste):
            if k > 0:
                t.insert("end", " > ")
            t.insert("end", x, "cible" if x in cibles else "")
        t.insert("end", "\n")
        if active:
            t.tag_add("active", debut, t.index("end-1c"))
            t.tag_raise("cible")

    def dessiner(self):
        c = self.canvas
        c.delete("all")
        largeur = max(c.winfo_width(), 620)
        x_etu = 110
        x_etab = largeur - 150
        ecart = 46
        haut = 60

        etus = list(self.etudiants)
        etabs = list(self.etablissements)
        # les établissements avec plusieurs places prennent plus de hauteur
        y_etu = {e: haut + k * ecart for k, e in enumerate(etus)}
        total_etu = len(etus) * ecart
        total_etab = len(etabs) * ecart
        decal = max(0, (total_etu - total_etab) / 2)
        y_etab = {p: haut + decal + k * ecart for k, p in enumerate(etabs)}
        bas = max(total_etu, total_etab) + haut + 20
        c.configure(scrollregion=(0, 0, largeur, bas))

        c.create_text(x_etu, 25, text="Étudiants", font=("TkDefaultFont", 12, "bold"), fill=TEXTE)
        c.create_text(x_etab, 25, text="Établissements", font=("TkDefaultFont", 12, "bold"), fill=TEXTE)
        titre = "Fin" if self.fini else "Étape " + str(self.num)
        c.create_text(largeur / 2, 25, text=titre, font=("TkDefaultFont", 11), fill="gray30")

        # traits des affectations provisoires
        for p, admis in self.acceptes.items():
            for e in admis:
                c.create_line(x_etu + 18, y_etu[e], x_etab - 45, y_etab[p], fill=COULEUR_AFFECTE, width=2)

        # flèche de l'étape en cours
        d = self.derniere
        if d is not None and d["etab"] is not None:
            i, p = d["etudiant"], d["etab"]
            couleur = ROUGE if d["type"] == "refuse" else VERT
            c.create_line(x_etu + 18, y_etu[i], x_etab - 45, y_etab[p], fill=couleur, width=4,
                          arrow="last", arrowshape=(14, 16, 6),
                          dash=(6, 4) if d["type"] == "refuse" else None)
            if d["type"] == "remplace":
                a = d["autre"]
                c.create_line(x_etab - 45, y_etab[p], x_etu + 18, y_etu[a], fill=ROUGE, width=2,
                              dash=(4, 3), arrow="last")
                c.create_text(x_etu - 45, y_etu[a], text="rejeté", fill=ROUGE, anchor="e")

        # étudiants
        for e in etus:
            if e in self.epuises:
                coul = COULEUR_EPUISE
            elif e in self.rejetes:
                coul = COULEUR_LIBRE
            else:
                coul = COULEUR_AFFECTE
            epais = 3 if (d is not None and d["etudiant"] == e) else 1
            c.create_oval(x_etu - 18, y_etu[e] - 18, x_etu + 18, y_etu[e] + 18,
                          fill=coul, outline="black", width=epais)
            c.create_text(x_etu, y_etu[e], text=e, font=("TkDefaultFont", 10, "bold"), fill=TEXTE)

        # établissements
        for p in etabs:
            cap = self.etablissements[p]["capacite"]
            nb = len(self.acceptes[p])
            epais = 3 if (d is not None and d["etab"] == p) else 1
            c.create_rectangle(x_etab - 45, y_etab[p] - 18, x_etab + 45, y_etab[p] + 18,
                               fill=COULEUR_ETAB_PLEIN if nb >= cap else COULEUR_ETAB,
                               outline="#4a2c75", width=epais)
            c.create_text(x_etab, y_etab[p], text=p + "  " + str(nb) + "/" + str(cap),
                          font=("TkDefaultFont", 10, "bold"), fill=TEXTE)
            if self.acceptes[p]:
                c.create_text(x_etab + 52, y_etab[p], anchor="w", fill="gray25",
                              text=", ".join(self.acceptes[p]))


# ============================================================
# 3. PROGRAMME PRINCIPAL
# ============================================================

if __name__ == "__main__":
    fenetre = tk.Tk()
    app = Interface(fenetre)
    fenetre.bind("<Configure>", lambda ev: app.dessiner() if ev.widget is fenetre else None)
    fenetre.mainloop()
