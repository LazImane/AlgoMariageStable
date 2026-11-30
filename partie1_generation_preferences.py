
import random


# ============================================================
# 1. GENERATION DES PREFERENCES
# ============================================================

def generer_preferences(n):

    candidats = ["C" + str(i) for i in range(1, n + 1)]
    universites = ["U" + str(i) for i in range(1, n + 1)]

    pref_candidats = {}
    pref_universites = {}

    # Preferences de chaque candidat
    for candidat in candidats:
        classement = universites.copy()
        random.shuffle(classement)
        pref_candidats[candidat] = classement

    # Preferences de chaque universite
    for universite in universites:
        classement = candidats.copy()
        random.shuffle(classement)
        pref_universites[universite] = classement

    return pref_candidats, pref_universites


# ============================================================
# 2. AFFICHAGE DES PREFERENCES
# ============================================================

def afficher_preferences(pref_candidats, pref_universites):

    print("\n========== PREFERENCES DES CANDIDATS ==========")

    for candidat, classement in pref_candidats.items():
        print(candidat, ":", " > ".join(classement))

    print("\n========== PREFERENCES DES UNIVERSITES ==========")

    for universite, classement in pref_universites.items():
        print(universite, ":", " > ".join(classement))


# ============================================================
# 3. PROGRAMME PRINCIPAL
# ============================================================

if __name__ == "__main__":

    print("GENERATION ALEATOIRE DES PREFERENCES")

    # Demander le nombre a l'utilisateur
    while True:
        try:
            n = int(input("\nDonnez le nombre de candidats et d'universites : "))

            if n > 0:
                break
            else:
                print("Veuillez donner un nombre positif.")

        except ValueError:
            print("Erreur : veuillez saisir un nombre entier.")

    # Generer les preferences
    pref_candidats, pref_universites = generer_preferences(n)

    # Afficher les resultats
    print("\nNombre de candidats :", n)
    print("Nombre d'universites :", n)

    afficher_preferences(pref_candidats, pref_universites)

    print("\nGeneration terminee avec succes !")
