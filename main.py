# ============================================================
# main.py : programme principal du projet "Algorithme du mariage stable"
# ============================================================
#
# C'est le point d'entrée du projet. Il propose un menu pour :
#   1. voir une démonstration complète :
#        génération des préférences -> algorithme du mariage stable
#        -> vérification de la stabilité -> mesure de la satisfaction
#   2. lancer les tests sur plusieurs jeux de données
#   3. ouvrir l'interface graphique (l'algorithme pas à pas)
#
#
# ============================================================

from partie1_generation_preferences import generer_preferences, afficher_preferences
from algomariagestable import mariage_stable
from satisfaction import mesurer, afficher
from tests_jeux_de_donnees import (vers_format_algo, vers_affect, paires_bloquantes,
                                   tester_jeux_faits_main, tester_jeux_aleatoires,
                                   tester_capacites_aleatoires)


# ------------------------------------------------------------
# 1. Démonstration complète
# ------------------------------------------------------------

def demonstration(n, seed):
    """Génère des préférences, lance l'algorithme, vérifie la stabilité
    et mesure la satisfaction."""

    # Génération des préférences
    pref_etu, pref_etab = generer_preferences(n, seed)
    print("\n========== PREFERENCES (n =", n, ", graine =", seed, ") ==========")
    afficher_preferences(pref_etu, pref_etab)

    # Algorithme du mariage stable
    etudiants, etablissements = vers_format_algo(pref_etu, pref_etab)
    resultat = mariage_stable(etudiants, etablissements)
    affect = vers_affect(resultat)

    print("\n========== AFFECTATION ==========")
    for etudiant in sorted(affect, key=lambda e: int(e[1:])):
        print(etudiant, "->", affect[etudiant])

    # Vérification de la stabilité
    bloquantes = paires_bloquantes(etudiants, etablissements, resultat)
    if bloquantes == []:
        print("\nStabilité : OUI, aucune paire bloquante")
    else:
        print("\nStabilité : NON, paires bloquantes :", bloquantes)

    # Mesure de la satisfaction
    print("\n========== SATISFACTION ==========")
    afficher(mesurer(affect, pref_etu, pref_etab))


# ------------------------------------------------------------
# 2. Tests sur plusieurs jeux de données
# ------------------------------------------------------------

def lancer_tests():
    ok1, tot1 = tester_jeux_faits_main()
    ok2, tot2, _ = tester_jeux_aleatoires()
    ok3, tot3 = tester_capacites_aleatoires()
    total_ok = ok1 + ok2 + ok3
    total = tot1 + tot2 + tot3
    print("\n========== BILAN GENERAL ==========")
    print(" ", total_ok, "/", total, "jeux de données corrects")


# ------------------------------------------------------------
# 3. Interface graphique
# ------------------------------------------------------------

def lancer_interface():
    try:
        import tkinter as tk
        from interface_graphique import Interface
    except ImportError:
        print("Impossible d'ouvrir l'interface graphique : Tkinter n'est pas installé.")
        return
    fenetre = tk.Tk()
    app = Interface(fenetre)
    fenetre.bind("<Configure>", lambda ev: app.dessiner() if ev.widget is fenetre else None)
    fenetre.mainloop()


# ------------------------------------------------------------
# Petite fonction pour lire un nombre entier au clavier
# ------------------------------------------------------------

def demander_entier(question, defaut):
    reponse = input(question + " (Entrée = " + str(defaut) + ") : ").strip()
    if reponse == "":
        return defaut
    try:
        return int(reponse)
    except ValueError:
        print("Ce n'est pas un nombre entier, on utilise", defaut)
        return defaut


# ------------------------------------------------------------
# Programme principal : le menu
# ------------------------------------------------------------

if __name__ == "__main__":
    while True:
        print("\n==============================================")
        print("        ALGORITHME DU MARIAGE STABLE")
        print("==============================================")
        print("  1. Démonstration (génération + algorithme + satisfaction)")
        print("  2. Lancer les tests sur plusieurs jeux de données")
        print("  3. Ouvrir l'interface graphique")
        print("  0. Quitter")
        choix = input("Votre choix : ").strip()

        if choix == "1":
            n = demander_entier("Nombre d'étudiants et d'établissements", 5)
            if n < 1:
                print("Le nombre doit être au moins 1.")
                continue
            seed = demander_entier("Graine aléatoire", 0)
            demonstration(n, seed)
        elif choix == "2":
            lancer_tests()
        elif choix == "3":
            lancer_interface()
        elif choix == "0":
            print("Au revoir !")
            break
        else:
            print("Choix invalide, tapez 1, 2, 3 ou 0.")