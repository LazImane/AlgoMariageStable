# ============================================================
# Q : Tester le programme sur plusieurs jeux de données
# ============================================================
#
# Idée : on lance mariage_stable() (algomariagestable.py) sur beaucoup de
# jeux de données différents, et pour chacun on vérifie que le résultat
# est correct :
#   - capacités respectées (pas plus d'étudiants que de places)
#   - aucun étudiant affecté deux fois
#   - chaque étudiant est affecté à un établissement de SA liste
#   - l'affectation est STABLE (aucune paire bloquante)
#   - pour les petits cas : on compare avec la force brute
#     (le résultat doit être l'affectation stable optimale pour les étudiants)
#   - pour les cas faits à la main : on compare avec le résultat attendu
#
# Jeux de données testés :
#   1. petits exemples faits à la main (exemple du cours, exemple de algomariagestable.py)
#   2. cas limites (n = 1, préférences identiques, tout le monde a son 1er choix,
#      conflit total, capacités > 1, plus d'étudiants que de places,
#      listes incomplètes)
#   3. préférences aléatoires (generer_preferences de la partie 1)
#      pour n = 3, 5, 10, 50, 100, 200 avec plusieurs graines
#
# On réutilise le code du groupe SANS le modifier :
#   algomariagestable.py             -> mariage_stable()
#   partie1_generation_preferences.py -> generer_preferences()
#   satisfaction.py                  -> mesurer()
#
# Lancer :  python3 tests_jeux_de_donnees.py
# ============================================================

import io
import itertools
import time
import contextlib

# algomariagestable.py affiche beaucoup de choses (print de debug) et lance
# son exemple dès l'import : on cache ces affichages pour garder un résultat lisible.
with contextlib.redirect_stdout(io.StringIO()):
    from algomariagestable import mariage_stable

from partie1_generation_preferences import generer_preferences
from satisfaction import mesurer


# ============================================================
# 1. CONVERSIONS ENTRE LES FORMATS DU GROUPE
# ============================================================
#
# generer_preferences() donne :
#   pref_candidats   = {"C1": ["U2", "U1", ...], ...}
#   pref_universites = {"U1": ["C3", "C1", ...], ...}
# mariage_stable() attend :
#   etudiants      = {"C1": {"preferences": [...]}, ...}
#   etablissements = {"U1": {"capacite": 1, "preferences": [...]}, ...}
# mariage_stable() renvoie :  {"U1": ["C3"], "U2": [], ...}
# satisfaction.mesurer() attend :  affect = {"C3": "U1", ...}

def vers_format_algo(pref_etu, pref_etab, capacites=None):
    """Transforme des listes de préférences en dictionnaires pour mariage_stable()."""
    etudiants = {}
    for e in pref_etu:
        etudiants[e] = {"preferences": pref_etu[e]}
    etablissements = {}
    for p in pref_etab:
        cap = 1
        if capacites is not None:
            cap = capacites[p]
        etablissements[p] = {"capacite": cap, "preferences": pref_etab[p]}
    return etudiants, etablissements


def vers_affect(resultat):
    """{"U1": ["C3"], ...}  ->  {"C3": "U1", ...}"""
    affect = {}
    for p in resultat:
        for e in resultat[p]:
            affect[e] = p
    return affect


def lancer_algo(etudiants, etablissements):
    """Lance mariage_stable() sans ses affichages de debug, et mesure le temps."""
    debut = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        resultat = mariage_stable(etudiants, etablissements)
    duree = time.perf_counter() - debut
    return resultat, duree


# ============================================================
# 2. VERIFICATIONS
# ============================================================

def prefere(liste_pref, a, b):
    """Vrai si a est avant b dans liste_pref (b = None veut dire 'rien')."""
    if a not in liste_pref:
        return False
    if b is None or b not in liste_pref:
        return True
    return liste_pref.index(a) < liste_pref.index(b)


def paires_bloquantes(etudiants, etablissements, resultat):
    """Liste des paires (e, p) qui bloquent l'affectation.
    (e, p) bloque si :
       - e préfère p à ce qu'il a obtenu (ou e n'a rien et p est dans sa liste)
       - ET p a encore de la place, ou p préfère e à son pire admis."""
    affect = vers_affect(resultat)
    bloquantes = []
    for e in etudiants:
        obtenu = affect.get(e)          # None si e n'est pas affecté
        for p in etudiants[e]["preferences"]:
            if p == obtenu:
                break                   # les suivants sont moins bien : on arrête
            if not prefere(etudiants[e]["preferences"], p, obtenu):
                continue
            pref_p = etablissements[p]["preferences"]
            if e not in pref_p:
                continue                # p n'accepte pas e
            admis = resultat[p]
            if len(admis) < etablissements[p]["capacite"]:
                bloquantes.append((e, p))   # place libre
            else:
                pire = max(admis, key=pref_p.index)
                if prefere(pref_p, e, pire):
                    bloquantes.append((e, p))
    return bloquantes


def verifier(etudiants, etablissements, resultat):
    """Renvoie la liste des erreurs trouvées (liste vide = tout va bien)."""
    erreurs = []
    deja_vus = []
    for p in resultat:
        if len(resultat[p]) > etablissements[p]["capacite"]:
            erreurs.append("capacité dépassée pour " + p)
        for e in resultat[p]:
            if e in deja_vus:
                erreurs.append(e + " est affecté deux fois")
            deja_vus.append(e)
            if p not in etudiants[e]["preferences"]:
                erreurs.append(e + " affecté à " + p + " qui n'est pas dans sa liste")
    bloq = paires_bloquantes(etudiants, etablissements, resultat)
    if bloq:
        erreurs.append("NON STABLE, paires bloquantes : " + str(bloq[:5]))
    return erreurs


def toutes_affectations_stables(etudiants, etablissements):
    """Force brute (petits cas, capacités 1) : on essaie TOUTES les affectations
    possibles et on garde les stables."""
    liste_e = list(etudiants)
    choix_possibles = list(etablissements) + [None] * len(liste_e)
    stables = []
    for choix in set(itertools.permutations(choix_possibles, len(liste_e))):
        resultat = {p: [] for p in etablissements}
        valide = True
        for e, p in zip(liste_e, choix):
            if p is None:
                continue
            if p not in etudiants[e]["preferences"] or e not in etablissements[p]["preferences"]:
                valide = False
            else:
                resultat[p].append(e)
        if valide and not paires_bloquantes(etudiants, etablissements, resultat):
            stables.append(vers_affect(resultat))
    return stables


def est_optimal_etudiants(etudiants, etablissements, resultat):
    """Gale-Shapley côté étudiants doit donner à CHAQUE étudiant le meilleur
    établissement qu'il peut avoir dans une affectation stable."""
    affect = vers_affect(resultat)
    stables = toutes_affectations_stables(etudiants, etablissements)
    for e in etudiants:
        for autre in stables:
            if autre.get(e) is not None and prefere(etudiants[e]["preferences"], autre[e], affect.get(e)) \
                    and autre[e] != affect.get(e):
                return False, len(stables)
    return True, len(stables)


# ============================================================
# 3. LES JEUX DE DONNEES
# ============================================================

def jeux_faits_main():
    """Petits exemples écrits à la main + cas limites.
    Chaque jeu : (nom, pref_etu, pref_etab, capacites, resultat_attendu)"""
    jeux = []

    # Exemple du cours (le même que dans satisfaction.py)
    jeux.append(("exemple du cours",
                 {"i1": ["s2", "s1", "s3"], "i2": ["s1", "s2", "s3"], "i3": ["s1", "s2", "s3"]},
                 {"s1": ["i1", "i3", "i2"], "s2": ["i2", "i1", "i3"], "s3": ["i2", "i1", "i3"]},
                 None,
                 {"i1": "s1", "i2": "s2", "i3": "s3"}))

    # Exemple manuel de algomariagestable.py
    jeux.append(("exemple de algomariagestable.py",
                 {"E0": ["P0", "P1", "P2"], "E1": ["P2", "P1", "P0"], "E2": ["P0", "P2", "P1"]},
                 {"P0": ["E0", "E1", "E2"], "P1": ["E0", "E2", "E1"], "P2": ["E1", "E0", "E2"]},
                 None,
                 {"E0": "P0", "E1": "P2", "E2": "P1"}))

    # Cas limite : une seule personne de chaque côté
    jeux.append(("n = 1", {"C1": ["U1"]}, {"U1": ["C1"]}, None, {"C1": "U1"}))

    # Préférences identiques : tout le monde a la même liste.
    # Une seule affectation stable : le k-ième étudiant va au k-ième établissement.
    n = 5
    etus = ["C" + str(i) for i in range(1, n + 1)]
    etabs = ["U" + str(i) for i in range(1, n + 1)]
    jeux.append(("préférences identiques (n=5)",
                 {e: etabs.copy() for e in etus},
                 {p: etus.copy() for p in etabs},
                 None,
                 {etus[k]: etabs[k] for k in range(n)}))

    # Déjà stable : chacun est le 1er choix de son 1er choix
    jeux.append(("tout le monde a son 1er choix (n=4)",
                 {"C1": ["U1", "U2", "U3", "U4"], "C2": ["U2", "U1", "U3", "U4"],
                  "C3": ["U3", "U4", "U1", "U2"], "C4": ["U4", "U3", "U2", "U1"]},
                 {"U1": ["C1", "C2", "C3", "C4"], "U2": ["C2", "C1", "C3", "C4"],
                  "U3": ["C3", "C4", "C1", "C2"], "U4": ["C4", "C3", "C2", "C1"]},
                 None,
                 {"C1": "U1", "C2": "U2", "C3": "U3", "C4": "U4"}))

    # Conflit total : les étudiants veulent U1>U2>U3 en "tournant",
    # les établissements les classent dans l'ordre inverse.
    # Plusieurs affectations stables existent ; côté étudiants -> chacun son 1er choix.
    jeux.append(("conflit total (n=3)",
                 {"C1": ["U1", "U2", "U3"], "C2": ["U2", "U3", "U1"], "C3": ["U3", "U1", "U2"]},
                 {"U1": ["C2", "C3", "C1"], "U2": ["C3", "C1", "C2"], "U3": ["C1", "C2", "C3"]},
                 None,
                 {"C1": "U1", "C2": "U2", "C3": "U3"}))

    # Capacités > 1 : 6 étudiants, 2 établissements de 3 places
    jeux.append(("capacités 3+3 (6 étudiants)",
                 {"C1": ["U1", "U2"], "C2": ["U1", "U2"], "C3": ["U1", "U2"],
                  "C4": ["U1", "U2"], "C5": ["U2", "U1"], "C6": ["U1", "U2"]},
                 {"U1": ["C6", "C5", "C4", "C3", "C2", "C1"],
                  "U2": ["C1", "C2", "C3", "C4", "C5", "C6"]},
                 {"U1": 3, "U2": 3},
                 {"C6": "U1", "C4": "U1", "C3": "U1", "C1": "U2", "C2": "U2", "C5": "U2"}))

    # Plus d'étudiants que de places : 4 étudiants, 2 places -> 2 sans affectation
    jeux.append(("plus d'étudiants que de places",
                 {"C1": ["U1", "U2"], "C2": ["U1", "U2"], "C3": ["U2", "U1"], "C4": ["U2", "U1"]},
                 {"U1": ["C4", "C3", "C2", "C1"], "U2": ["C1", "C2", "C3", "C4"]},
                 None,
                 {"C4": "U1", "C1": "U2"}))

    # Listes incomplètes côté étudiants : C3 ne veut que U1
    jeux.append(("listes incomplètes",
                 {"C1": ["U1", "U2", "U3"], "C2": ["U1", "U2"], "C3": ["U1"]},
                 {"U1": ["C1", "C2", "C3"], "U2": ["C2", "C1", "C3"], "U3": ["C3", "C2", "C1"]},
                 None,
                 {"C1": "U1", "C2": "U2"}))

    return jeux


# ============================================================
# 4. LANCEMENT DES TESTS
# ============================================================

def tester_jeux_faits_main():
    print("\n========== 1) JEUX FAITS A LA MAIN ET CAS LIMITES ==========")
    nb_ok = 0
    jeux = jeux_faits_main()
    for nom, pref_etu, pref_etab, capacites, attendu in jeux:
        etudiants, etablissements = vers_format_algo(pref_etu, pref_etab, capacites)
        resultat, duree = lancer_algo(etudiants, etablissements)
        affect = vers_affect(resultat)
        erreurs = verifier(etudiants, etablissements, resultat)
        if affect != attendu:
            erreurs.append("résultat " + str(affect) + " au lieu de " + str(attendu))
        # Force brute seulement si toutes les capacités valent 1
        if capacites is None:
            optimal, nb_stables = est_optimal_etudiants(etudiants, etablissements, resultat)
            if not optimal:
                erreurs.append("pas optimal pour les étudiants")
            info = str(nb_stables) + " affectation(s) stable(s) au total"
        else:
            info = "capacités > 1"
        if erreurs:
            print("  [ECHEC]", nom, ":", erreurs)
        else:
            nb_ok = nb_ok + 1
            print("  [OK]   ", nom, "->", affect, "(" + info + ")")
    print("  Bilan :", nb_ok, "/", len(jeux), "jeux corrects")
    return nb_ok, len(jeux)


def tester_jeux_aleatoires(tailles=(3, 5, 10, 50, 100, 200), nb_graines=5):
    print("\n========== 2) PREFERENCES ALEATOIRES (partie 1) ==========")
    print("  n    | graines | stables | optimal (force brute) | temps moyen | satisf. étu | satisf. étab")
    nb_ok = 0
    nb_total = 0
    lignes = []
    for n in tailles:
        nb_stables_ok = 0
        nb_optimal_ok = 0
        temps = []
        satisf_etu = []
        satisf_etab = []
        for graine in range(nb_graines):
            pref_etu, pref_etab = generer_preferences(n, seed=graine)
            etudiants, etablissements = vers_format_algo(pref_etu, pref_etab)
            resultat, duree = lancer_algo(etudiants, etablissements)
            temps.append(duree)
            erreurs = verifier(etudiants, etablissements, resultat)
            affect = vers_affect(resultat)
            if len(affect) != n:
                erreurs.append("tout le monde n'est pas affecté")
            if n <= 5:      # force brute : n! affectations, trop long au-delà
                optimal, _ = est_optimal_etudiants(etudiants, etablissements, resultat)
                if optimal:
                    nb_optimal_ok = nb_optimal_ok + 1
                else:
                    erreurs.append("pas optimal")
            if erreurs:
                print("  [ECHEC] n =", n, "graine =", graine, ":", erreurs)
            else:
                nb_stables_ok = nb_stables_ok + 1
                nb_ok = nb_ok + 1
            nb_total = nb_total + 1
            mes = mesurer(affect, pref_etu, pref_etab)
            satisf_etu.append(mes["etudiants"]["satisfaction_nash_pct"])
            satisf_etab.append(mes["etablissements"]["satisfaction_nash_pct"])

        optimal_txt = str(nb_optimal_ok) + "/" + str(nb_graines) if n <= 5 else "non testé"
        moy_t = sum(temps) / len(temps)
        moy_etu = sum(satisf_etu) / len(satisf_etu)
        moy_etab = sum(satisf_etab) / len(satisf_etab)
        print("  %-4d | %-7d | %d/%-5d | %-21s | %8.4f s  | %8.1f %%  | %8.1f %%"
              % (n, nb_graines, nb_stables_ok, nb_graines, optimal_txt, moy_t, moy_etu, moy_etab))
        lignes.append((n, nb_stables_ok, nb_graines, moy_t, moy_etu, moy_etab))
    print("  Bilan :", nb_ok, "/", nb_total, "jeux aléatoires corrects")
    return nb_ok, nb_total, lignes


def tester_capacites_aleatoires(nb_jeux=20, seed=0):
    """Jeux aléatoires avec des capacités > 1 (plusieurs places par établissement)."""
    import random
    rng = random.Random(seed)
    print("\n========== 3) ALEATOIRE AVEC CAPACITES > 1 ==========")
    nb_ok = 0
    for k in range(nb_jeux):
        nb_etabs = rng.randint(2, 6)
        capacites = {"U" + str(i): rng.randint(1, 5) for i in range(1, nb_etabs + 1)}
        nb_etus = rng.randint(2, 25)
        etus = ["C" + str(i) for i in range(1, nb_etus + 1)]
        pref_etu = {}
        for e in etus:
            liste = list(capacites)
            rng.shuffle(liste)
            pref_etu[e] = liste
        pref_etab = {}
        for p in capacites:
            liste = etus.copy()
            rng.shuffle(liste)
            pref_etab[p] = liste
        etudiants, etablissements = vers_format_algo(pref_etu, pref_etab, capacites)
        resultat, _ = lancer_algo(etudiants, etablissements)
        erreurs = verifier(etudiants, etablissements, resultat)
        places = sum(capacites.values())
        if len(vers_affect(resultat)) != min(places, nb_etus):
            erreurs.append("nombre d'affectés incorrect")
        if erreurs:
            print("  [ECHEC] jeu", k, ":", erreurs)
        else:
            nb_ok = nb_ok + 1
    print("  Bilan :", nb_ok, "/", nb_jeux, "jeux corrects (2 à 6 établissements, 1 à 5 places, 2 à 25 étudiants)")
    return nb_ok, nb_jeux


# ============================================================
# 5. PROGRAMME PRINCIPAL
# ============================================================

if __name__ == "__main__":
    print("TEST DU MARIAGE STABLE SUR PLUSIEURS JEUX DE DONNEES")
    ok1, tot1 = tester_jeux_faits_main()
    ok2, tot2, _ = tester_jeux_aleatoires()
    ok3, tot3 = tester_capacites_aleatoires()
    total_ok = ok1 + ok2 + ok3
    total = tot1 + tot2 + tot3
    print("\n========== BILAN GENERAL ==========")
    print(" ", total_ok, "/", total, "jeux de données corrects")
    if total_ok == total:
        print("  Toutes les affectations sont stables : le programme fonctionne !")
    else:
        print("  Attention : certains jeux échouent (voir [ECHEC] plus haut).")
