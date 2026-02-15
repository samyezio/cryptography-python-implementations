chaine = input("Veuillez entrez la chaine à chiffrer : ")
key = int(input("Veuillez entrer la clé : "))

chaine_chiffre = ""

for lettre in chaine:
    if "A" <= lettre <= "Z":  
        posmaj = (ord(lettre) - ord("A") + key) % 26 + ord("A")
        lettre_chiffre = chr(posmaj)
    elif "a" <= lettre <= "z":  
        posmin = (ord(lettre) - ord("a") + key) % 26 + ord("a")
        lettre_chiffre = chr(posmin)
    else:  
        lettre_chiffre = lettre
    
    chaine_chiffre += lettre_chiffre

print("La chaîne chiffrée est :", chaine_chiffre)

