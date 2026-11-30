# ============================================================
# Q3 : mesurer la satisfaction des étudiants
#              et des établissements
# ============================================================
#
# Idée : pour chaque personne, on regarde le RANG de ce qu'elle a obtenu
# dans sa liste de préférences.
#     rang 1 = son 1er choix "Happy :)"
#     rang n = son dernier choix "Sad :("
#
# Pour chaque côté (étudiants, puis établissements), on calcule :
#   - la satisfaction globale (en %) : moyenne géométrique des utilités
#   - le top-1 (en %) : combien ont leur 1er choix
#   - le top-3 (en %) : combien ont un de leurs 3 premiers choix
#   - le pire rang : le rang de la personne la plus mal servie
#   - le rang moyen
#   - l'histogramme : combien ont leur 1er choix, leur 2e choix, etc.
#
# Format des données :
#   pref_etu  = {"C1": ["U4", "U1", "U3", "U2"], ...}   (liste de chaque étudiant)
#   pref_etab = {"U1": ["C4", "C3", "C2", "C1"], ...}   (liste de chaque établissement)
#   affect    = {"C3": "U1", "C2": "U2", ...}           (résultat de l'algorithme)
# ============================================================


def rang(liste_pref, partenaire):
    """Donne la position du partenaire dans la liste (1 = premier choix)."""
    position = liste_pref.index(partenaire)   
    return position + 1                       


def utilite(r, n):
    """Transforme un rang en utilité.
    1er choix -> 1   ...   dernier choix -> 1/n """
    return (n - r + 1) / n


def rangs_des_etudiants(affect, pref_etu):
    """Liste des rangs obtenus par les étudiants."""
    liste_rangs = []
    for etudiant in affect:
        etab_obtenu = affect[etudiant]
        r = rang(pref_etu[etudiant], etab_obtenu)
        liste_rangs.append(r)
    return liste_rangs


def rangs_des_etablissements(affect, pref_etab):
    """Liste des rangs obtenus par les établissements."""
    liste_rangs = []
    for etudiant in affect:
        etab = affect[etudiant]
        r = rang(pref_etab[etab], etudiant)
        liste_rangs.append(r)
    return liste_rangs


def satisfaction_globale(liste_rangs, n):
    """Moyenne géométrique des utilités en %.
    On multiplie les utilités de tout le monde, puis on prend la racine.
    (On prend la racine de chaque utilité au fur et à mesure,
     sinon le produit devient trop petit quand n est grand.)"""
    nb = len(liste_rangs)
    resultat = 1
    for r in liste_rangs:
        resultat = resultat * utilite(r, n) ** (1 / nb)
    return resultat * 100


def pourcentage_top_k(liste_rangs, k):
    """% de personnes qui ont obtenu un de leurs k premiers choix."""
    compteur = 0
    for r in liste_rangs:
        if r <= k:
            compteur = compteur + 1
    return compteur * 100 / len(liste_rangs)


def histogramme(liste_rangs, n):
    """histo[0] = nb de 1ers choix, histo[1] = nb de 2es choix ...."""
    histo = [0] * n                  # une case par rang possible au départ 0
    for r in liste_rangs:
        histo[r - 1] = histo[r - 1] + 1
    return histo


def indicateurs(liste_rangs, n):
    return {
        "satisfaction_nash_pct": satisfaction_globale(liste_rangs, n),
        "top1_pct": pourcentage_top_k(liste_rangs, 1),
        "top3_pct": pourcentage_top_k(liste_rangs, 3),
        "pire_rang": max(liste_rangs),
        "rang_moyen": sum(liste_rangs) / len(liste_rangs),
        "histogramme": histogramme(liste_rangs, n),
    }


def mesurer(affect, pref_etu, pref_etab):
    """FONCTION PRINCIPALE"""
    n = len(pref_etu)
    rangs_etu = rangs_des_etudiants(affect, pref_etu)
    rangs_etab = rangs_des_etablissements(affect, pref_etab)
    return {
        "etudiants": indicateurs(rangs_etu, n),
        "etablissements": indicateurs(rangs_etab, n),
    }


def qui_est_mieux_servi(mesures):
    """Règle des médailles : le côté qui a le plus de 1ers choix gagne.
    En cas d'égalité, on regarde les 2es choix, puis les 3es, etc."""
    histo_etu = mesures["etudiants"]["histogramme"]
    histo_etab = mesures["etablissements"]["histogramme"]
    for i in range(len(histo_etu)):
        if histo_etu[i] > histo_etab[i]:
            return "les étudiants"
        if histo_etab[i] > histo_etu[i]:
            return "les établissements"
    return "égalité"


def afficher(mesures):
    """Affiche les résultats"""
    for cote in ["etudiants", "etablissements"]:
        m = mesures[cote]
        print(cote)
        print("   satisfaction globale :", round(m["satisfaction_nash_pct"]), "%")
        print("   top-1                :", round(m["top1_pct"]), "%")
        print("   top-3                :", round(m["top3_pct"]), "%")
        print("   pire rang            :", m["pire_rang"])
        print("   rang moyen           :", round(m["rang_moyen"], 2))
        print("   histogramme          :", m["histogramme"])
    print("Les mieux servis :", qui_est_mieux_servi(mesures))


# ------------------------------------------------------------
# Petit test avec l'exemple du cours
# ---------------------------------------------------------
if __name__ == "__main__":
    pref_etu = {
        "i1": ["s2", "s1", "s3"],
        "i2": ["s1", "s2", "s3"],
        "i3": ["s1", "s2", "s3"],
    }
    pref_etab = {
        "s1": ["i1", "i3", "i2"],
        "s2": ["i2", "i1", "i3"],
        "s3": ["i2", "i1", "i3"],
    }
    affect = {"i1": "s1", "i2": "s2", "i3": "s3"}   # résultat du mariage stable

    print("Exemple du cours :")
    afficher(mesurer(affect, pref_etu, pref_etab))