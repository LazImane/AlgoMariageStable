#exemple manuel juste pour tester

etudiants_ex = {
    "E0": {    
        "preferences": ["P0", "P1", "P2"]
    },
    "E1": {
        "preferences": ["P2", "P1", "P0"]
    },
    "E2": {
        "preferences": ["P0", "P2", "P1"]
    }
}

etablissements_ex = {
    "P0": {
        "capacite": 1,
        "preferences": ["E0", "E1", "E2"]
    },
    "P1": {
        "capacite": 1,
        "preferences": ["E0", "E2", "E1"]
    },
    "P2": {
        "capacite": 1,
        "preferences": ["E1", "E0", "E2"]
    }
}

def mariage_stable(etudiants, etablissement):
    priorite={}
    for i in etudiants:
         priorite[i]=0
    liste_rejetee= list(etudiants.keys())
    acceptes_temp = {p: [] for p in etablissement} 
    """
    acceptes temp gives back something of this form:
    acceptes_temp = {
    "P0": [],
    "P1": [],
    "P2": []
}
    """

    while liste_rejetee:# = not empty? 
        for i in (liste_rejetee.copy()):
            print(i)
            liste_pref= etudiants[i]["preferences"] #liste des preferences de l'etudiant i
            if(priorite[i] >= len(liste_pref)):#si on a consulté toutes les preferences d'un etudiant
               liste_rejetee.remove(i)
               continue
            etabl = etablissement[liste_pref[priorite[i]]] #find the matching etablissement in etablissements
            #etabl_accept = acceptes_temp[liste_pref[priorite]] #THIS!!! NEEDS TO BE CHANGED
            print(liste_pref)
            print(etabl)
            #print(etabl_accept)
            #print("len(acceptes_temp[liste_pref[priorite]])" , len(acceptes_temp[liste_pref[priorite[i]]]) , "VS", "etabl[capacite]" , etabl["capacite"])
        
            if len(acceptes_temp[liste_pref[priorite[i]]]) < etabl["capacite"]:
                #print("passed!")
                liste_rejetee.remove(i)
                acceptes_temp[liste_pref[priorite[i]]].append(i)
                print("on vient d'ajouter (cas etablissement vide)", i, " à ", liste_pref[priorite[i]])
                print("accepted for now: ", acceptes_temp)
                

            else:
                #for j in (acceptes_temp[liste_pref[priorite[i]]]):
                moins_pref_index= max(acceptes_temp[liste_pref[priorite[i]]], key=etabl["preferences"].index)
                print("letudiant le moins pref est:", moins_pref_index)
                if plus_prefere(i, moins_pref_index,etabl["preferences"]): #sinon il reste dans les rejetes?
                    liste_rejetee.append(moins_pref_index)
                    liste_rejetee.remove(i)
                    acceptes_temp[liste_pref[priorite[i]]].remove(moins_pref_index)
                    acceptes_temp[liste_pref[priorite[i]]].append(i)
                    print("on vient d'ajouter (cas etablissement plein)", i)
                    print("accepted students for ", moins_pref_index," are: " ,acceptes_temp[liste_pref[priorite[i]]])
                    print("REJETEE",liste_rejetee)
                    priorite[moins_pref_index]+=1
                else:
                    priorite[i]+=1 #idk wether i should make this a list for each individual candidate or not im trying this first 
                    print("priorite:", priorite)
    return acceptes_temp

def plus_prefere(i1,i2,liste_priorite):
    for i in range (len(liste_priorite)):
        if liste_priorite[i] == i1 :
            print(i1 , "plus prefere à ", i2)
            return True #i1>i2
        else:
            if liste_priorite[i] == i2: #i2>i1
                print(i2 , "plus prefere à ", i1)
                return False
    return True


print("resultats: ",mariage_stable(etudiants_ex,etablissements_ex))


            

        


