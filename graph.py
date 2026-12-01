# ============================================================
# Génère tous les graphes utilisés dans le rapport (section 4)
#
# Tous les tirages utilisent une graine (seed) : les graphes sont
# donc identiques à chaque exécution.
# ============================================================

import os
import random
import matplotlib.pyplot as plt

from partie1_generation_preferences import generer_preferences
from satisfaction import utilite, mesurer
from tests_jeux_de_donnees import vers_format_algo, vers_affect, lancer_algo

DOSSIER = "graphes"
NB_TIRAGES = 20                         # chaque valeur = moyenne sur 20 tirages
TAILLES = [5, 10, 20, 50, 100, 200]     # valeurs de n testées
BLEU = "#2a7ab9"
ORANGE = "#f07032"
ROUGE = "#d9534f"


# ============================================================
# 1. OUTILS
# ============================================================

def executer(pref_etu, pref_etab):
    """Lance le mariage stable et renvoie l'affectation {étudiant: établissement}."""
    etudiants, etablissements = vers_format_algo(pref_etu, pref_etab)
    resultat, duree = lancer_algo(etudiants, etablissements)
    return vers_affect(resultat)


def moyennes(generateur, n):
    """Moyenne des indicateurs sur NB_TIRAGES tirages (seed = 0, 1, 2, ...)."""
    noms = ["satisfaction_nash_pct", "top1_pct", "top3_pct", "pire_rang"]
    total = {"etudiants": {}, "etablissements": {}}
    for cote in total:
        for nom in noms:
            total[cote][nom] = 0

    for seed in range(NB_TIRAGES):
        pref_etu, pref_etab = generateur(n, seed)
        mesures = mesurer(executer(pref_etu, pref_etab), pref_etu, pref_etab)
        for cote in total:
            for nom in noms:
                total[cote][nom] += mesures[cote][nom]

    for cote in total:
        for nom in noms:
            total[cote][nom] = total[cote][nom] / NB_TIRAGES
    return total


def style(ax, titre, texte_x, texte_y):
    """Titre, noms des axes et style simple."""
    ax.set_title(titre, loc="left", fontsize=11)
    ax.set_xlabel(texte_x)
    ax.set_ylabel(texte_y)
    ax.grid(axis="y", color="#e5e5e5")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def deux_courbes(ax, valeurs_etu, valeurs_etab):
    """Courbe des étudiants (bleu) et des établissements (orange) selon n."""
    ax.plot(TAILLES, valeurs_etu, color=BLEU, linewidth=2, marker="o", label="Étudiants")
    ax.plot(TAILLES, valeurs_etab, color=ORANGE, linewidth=2, marker="o", label="Établissements")
    ax.set_xscale("log")                # pour bien voir 5, 10, 20... et 200
    ax.set_xticks(TAILLES)
    ax.set_xticklabels([str(n) for n in TAILLES])
    ax.minorticks_off()
    ax.legend(frameon=False)


def enregistrer(fig, nom_fichier):
    chemin = os.path.join(DOSSIER, nom_fichier)
    fig.tight_layout()
    fig.savefig(chemin, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("Graphe enregistré :", chemin)


# ============================================================
# 2. GÉNÉRATEURS POUR LES TYPES DE DONNÉES
# ============================================================

def generer_correlees(n, seed=None, bruit=0.3):
    """Chaque établissement a une popularité commune et chaque étudiant une note commune.
    Chacun classe les autres selon cette popularité / note + un peu de hasard (bruit)."""
    rng = random.Random(seed)
    etudiants = ["C" + str(i) for i in range(1, n + 1)]
    etablissements = ["U" + str(i) for i in range(1, n + 1)]

    popularite = {}
    for u in etablissements:
        popularite[u] = rng.random()
    note = {}
    for c in etudiants:
        note[c] = rng.random()

    pref_etu = {}
    for c in etudiants:
        score = {}
        for u in etablissements:
            score[u] = popularite[u] + bruit * rng.random()
        pref_etu[c] = sorted(etablissements, key=lambda u: score[u], reverse=True)

    pref_etab = {}
    for u in etablissements:
        score = {}
        for c in etudiants:
            score[c] = note[c] + bruit * rng.random()
        pref_etab[u] = sorted(etudiants, key=lambda c: score[c], reverse=True)

    return pref_etu, pref_etab


def generer_identiques(n, seed=None):
    """Tous les étudiants ont la même liste, et tous les établissements aussi."""
    rng = random.Random(seed)
    etudiants = ["C" + str(i) for i in range(1, n + 1)]
    etablissements = ["U" + str(i) for i in range(1, n + 1)]

    liste_etab = etablissements.copy()
    rng.shuffle(liste_etab)
    liste_etu = etudiants.copy()
    rng.shuffle(liste_etu)

    pref_etu = {}
    for c in etudiants:
        pref_etu[c] = liste_etab.copy()
    pref_etab = {}
    for u in etablissements:
        pref_etab[u] = liste_etu.copy()
    return pref_etu, pref_etab


# ============================================================
# 3. LES GRAPHES
# ============================================================

def graphe_moyenne_geometrique():
    """Pourquoi la moyenne géométrique : situation A vs situation B (n = 10)."""
    n = 10
    rangs_A = [1] * 8 + [10] * 2        # 8 agents au 1er choix, 2 au dernier
    rangs_B = [3] * 10                  # tous au 3e choix

    def moyenne_simple(rangs):
        total = 0
        for r in rangs:
            total += utilite(r, n)
        return 100 * total / len(rangs)

    def moyenne_geometrique(rangs):
        produit = 1
        for r in rangs:
            produit *= utilite(r, n) ** (1 / len(rangs))
        return 100 * produit

    valeurs_A = [moyenne_simple(rangs_A), moyenne_geometrique(rangs_A)]
    valeurs_B = [moyenne_simple(rangs_B), moyenne_geometrique(rangs_B)]

    fig, ax = plt.subplots(figsize=(7, 4.2))
    x = [0, 1]
    barres_A = ax.bar([i - 0.17 for i in x], valeurs_A, 0.34, color=ROUGE,
                      label="A : 8 agents au 1er choix, 2 au dernier")
    barres_B = ax.bar([i + 0.17 for i in x], valeurs_B, 0.34, color=BLEU,
                      label="B : les 10 agents au 3e choix")
    for barres in (barres_A, barres_B):
        for b in barres:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5,
                    f"{b.get_height():.0f} %", ha="center", fontsize=12, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(["Moyenne simple\n(A semble meilleure)",
                        "Moyenne géométrique\n(B est meilleure)"], fontsize=11)
    ax.set_ylim(0, 105)
    ax.set_ylabel("Satisfaction (%)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), frameon=False, fontsize=10)
    enregistrer(fig, "ex_satisfaction_globale.png")


def graphe_comparaison():
    """Nombre de 1ers, 2es, ... choix pour un tirage aléatoire (n = 20, seed = 0).
    On montre les 5 premiers rangs : ce sont eux qui décident la comparaison."""
    n = 20
    pref_etu, pref_etab = generer_preferences(n, 0)
    mesures = mesurer(executer(pref_etu, pref_etab), pref_etu, pref_etab)
    histo_etu = mesures["etudiants"]["histogramme"][:5]
    histo_etab = mesures["etablissements"]["histogramme"][:5]

    x = [0, 1, 2, 3, 4]
    fig, ax = plt.subplots(figsize=(6, 3.3))
    ax.bar([i - 0.2 for i in x], histo_etu, width=0.4, color=BLEU, label="Étudiants")
    ax.bar([i + 0.2 for i in x], histo_etab, width=0.4, color=ORANGE, label="Établissements")
    ax.text(-0.2, histo_etu[0] + 0.15, str(histo_etu[0]), ha="center")
    ax.text(0.2, histo_etab[0] + 0.15, str(histo_etab[0]), ha="center")
    ax.set_xticks(x)
    ax.set_xticklabels(["1er", "2e", "3e", "4e", "5e"])
    ax.set_ylim(0, max(histo_etu + histo_etab) + 1.5)
    ax.legend(frameon=False)
    style(ax, "Comparaison : nombre de 1ers, 2es, 3es... choix", "Choix obtenu", "Nb d'agents")
    enregistrer(fig, "ex_comparaison.png")


def graphes_selon_n():
    """Pire rang et top-1 / top-3 selon n (préférences aléatoires)."""
    res = {"etudiants": {"top1_pct": [], "top3_pct": [], "pire_rang": []},
           "etablissements": {"top1_pct": [], "top3_pct": [], "pire_rang": []}}

    print(f"{'n':>5} {'top-1 étu':>10} {'top-1 étab':>11} {'pire rang étu':>14} {'pire rang étab':>15}")
    for n in TAILLES:
        m = moyennes(generer_preferences, n)
        for cote in res:
            for nom in res[cote]:
                res[cote][nom].append(m[cote][nom])
        print(f"{n:>5} {m['etudiants']['top1_pct']:>9.1f}% {m['etablissements']['top1_pct']:>10.1f}% "
              f"{m['etudiants']['pire_rang']:>14.1f} {m['etablissements']['pire_rang']:>15.1f}")

    # Pire rang selon n
    fig, ax = plt.subplots(figsize=(7, 4.5))
    deux_courbes(ax, res["etudiants"]["pire_rang"], res["etablissements"]["pire_rang"])
    ax.set_ylim(bottom=0)
    style(ax, "Rang obtenu par l'agent le plus mal servi (moyenne sur 20 tirages)",
          "n", "Pire rang obtenu (plus bas = mieux)")
    enregistrer(fig, "pire_rang_selon_n.png")

    # Top-1 et top-3 selon n
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
    deux_courbes(ax1, res["etudiants"]["top1_pct"], res["etablissements"]["top1_pct"])
    ax1.set_ylim(0, 100)
    style(ax1, "Ont leur 1er choix", "n", "% des agents")
    deux_courbes(ax2, res["etudiants"]["top3_pct"], res["etablissements"]["top3_pct"])
    style(ax2, "Ont un de leurs 3 premiers choix", "n", "")
    enregistrer(fig, "top_k_selon_n.png")


def graphe_types_de_donnees(n=50):
    """Satisfaction globale pour 3 types de préférences (n = 50)."""
    types = {
        "aléatoires": generer_preferences,
        "corrélées": generer_correlees,
        "identiques": generer_identiques,
    }
    sat_etu = []
    sat_etab = []
    for nom in types:
        m = moyennes(types[nom], n)
        sat_etu.append(m["etudiants"]["satisfaction_nash_pct"])
        sat_etab.append(m["etablissements"]["satisfaction_nash_pct"])
        print(f"{nom:12} étudiants {sat_etu[-1]:.0f} %   établissements {sat_etab[-1]:.0f} %")

    x = [0, 1, 2]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar([i - 0.2 for i in x], sat_etu, width=0.4, color=BLEU, label="Étudiants")
    ax.bar([i + 0.2 for i in x], sat_etab, width=0.4, color=ORANGE, label="Établissements")
    for i in x:
        ax.text(i - 0.2, sat_etu[i] + 1, f"{sat_etu[i]:.0f} %", ha="center", fontsize=9)
        ax.text(i + 0.2, sat_etab[i] + 1, f"{sat_etab[i]:.0f} %", ha="center", fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(["Préférences\n" + nom for nom in types])
    ax.set_ylim(0, 105)
    ax.legend(frameon=False, loc="upper right")
    style(ax, f"Satisfaction selon le type de données (n = {n}, moyenne sur 20 tirages)",
          "", "Satisfaction globale (%)")
    enregistrer(fig, "types_de_donnees.png")


# ============================================================
# 4. PROGRAMME PRINCIPAL
# ============================================================

if __name__ == "__main__":
    os.makedirs(DOSSIER, exist_ok=True)
    graphe_moyenne_geometrique()
    graphe_comparaison()
    graphes_selon_n()
    graphe_types_de_donnees()