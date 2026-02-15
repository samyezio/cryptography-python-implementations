import numpy as np
from math import gcd

def pgcd_etendu(a, b):
    """
    Algorithme d'Euclide étendu pour trouver l'inverse modulaire
    Retourne (gcd, x, y) tel que a*x + b*y = gcd(a, b)
    """
    if a == 0:
        return b, 0, 1
    
    gcd_val, x1, y1 = pgcd_etendu(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    
    return gcd_val, x, y

def inverse_modulaire(a, m):
    """
    Trouve l'inverse modulaire de a modulo m
    Retourne None si l'inverse n'existe pas
    """
    gcd_val, x, y = pgcd_etendu(a, m)
    if gcd_val != 1:
        return None
    return (x % m + m) % m

def determinant_2x2(matrice):
    """Calcule le déterminant d'une matrice 2x2"""
    return (matrice[0][0] * matrice[1][1] - matrice[0][1] * matrice[1][0]) % 26

def inverse_matrice_2x2(matrice):
    """
    Calcule l'inverse d'une matrice 2x2 modulo 26
    Retourne None si l'inverse n'existe pas
    """
    det = determinant_2x2(matrice)
    
    # Vérifier que le déterminant est inversible modulo 26
    det_inv = inverse_modulaire(det, 26)
    if det_inv is None:
        return None
    
    # Calculer la matrice adjointe
    adj = [[matrice[1][1], -matrice[0][1]], 
           [-matrice[1][0], matrice[0][0]]]
    
    # Multiplier par l'inverse du déterminant modulo 26
    inverse = [[(adj[i][j] * det_inv) % 26 for j in range(2)] for i in range(2)]
    
    return inverse

def lettre_vers_nombre(lettre):
    """Convertit une lettre en nombre (A=0, B=1, ..., Z=25)"""
    return ord(lettre.upper()) - ord('A')

def nombre_vers_lettre(nombre):
    """Convertit un nombre en lettre (0=A, 1=B, ..., 25=Z)"""
    return chr(nombre + ord('A'))

def preparer_texte(texte):
    """
    Prépare le texte pour le chiffrement Hill (supprime espaces, met en majuscules)
    Ajoute un 'X' si le nombre de lettres est impair
    """
    texte_clean = ''.join([c.upper() for c in texte if c.isalpha()])
    
    # Ajouter 'X' si longueur impaire pour le chiffrement bigraphique
    if len(texte_clean) % 2 != 0:
        texte_clean += 'X'
    
    return texte_clean

def chiffrement_hill_2x2(texte_clair, matrice_cle):
    """
    Chiffre un texte avec l'algorithme de Hill (cas bigraphique 2x2)
    
    Args:
        texte_clair: le texte à chiffrer
        matrice_cle: matrice 2x2 de chiffrement
    
    Returns:
        texte chiffré ou None si la matrice n'est pas valide
    """
    # Vérifier que le déterminant est inversible
    det = determinant_2x2(matrice_cle)
    if gcd(det, 26) != 1:
        print(f"Erreur: Le déterminant {det} n'est pas premier avec 26")
        print("La matrice n'est pas inversible modulo 26")
        return None
    
    texte_prep = preparer_texte(texte_clair)
    texte_chiffre = ""
    
    print(f"Texte préparé: {texte_prep}")
    print(f"Matrice de chiffrement:")
    for row in matrice_cle:
        print(f"  {row}")
    print(f"Déterminant: {det}")
    print()
    
    # Traiter par paires de lettres
    for i in range(0, len(texte_prep), 2):
        if i + 1 < len(texte_prep):
            # Convertir les lettres en nombres
            x1 = lettre_vers_nombre(texte_prep[i])
            x2 = lettre_vers_nombre(texte_prep[i + 1])
            
            # Multiplication matricielle: [a b] * [x1] = [y1]
            #                             [c d]   [x2]   [y2]
            y1 = (matrice_cle[0][0] * x1 + matrice_cle[0][1] * x2) % 26
            y2 = (matrice_cle[1][0] * x1 + matrice_cle[1][1] * x2) % 26
            
            # Convertir en lettres
            c1 = nombre_vers_lettre(y1)
            c2 = nombre_vers_lettre(y2)
            
            print(f"Paire: {texte_prep[i]}{texte_prep[i+1]} → [{x1}, {x2}]")
            print(f"  C1 = {matrice_cle[0][0]}×{x1} + {matrice_cle[0][1]}×{x2} = {matrice_cle[0][0]*x1 + matrice_cle[0][1]*x2} mod 26 = {y1} → {c1}")
            print(f"  C2 = {matrice_cle[1][0]}×{x1} + {matrice_cle[1][1]}×{x2} = {matrice_cle[1][0]*x1 + matrice_cle[1][1]*x2} mod 26 = {y2} → {c2}")
            print()
            
            texte_chiffre += c1 + c2
    
    return texte_chiffre

def dechiffrement_hill_2x2(texte_chiffre, matrice_cle):
    """
    Déchiffre un texte avec l'algorithme de Hill (cas bigraphique 2x2)
    
    Args:
        texte_chiffre: le texte à déchiffrer
        matrice_cle: matrice 2x2 de chiffrement originale
    
    Returns:
        texte déchiffré ou None si la matrice n'est pas valide
    """
    # Calculer la matrice inverse
    matrice_inverse = inverse_matrice_2x2(matrice_cle)
    if matrice_inverse is None:
        print("Erreur: Impossible de calculer l'inverse de la matrice")
        return None
    
    texte_prep = preparer_texte(texte_chiffre)
    texte_clair = ""
    
    print(f"Matrice inverse:")
    for row in matrice_inverse:
        print(f"  {row}")
    print()
    
    # Traiter par paires de lettres
    for i in range(0, len(texte_prep), 2):
        if i + 1 < len(texte_prep):
            # Convertir les lettres en nombres
            y1 = lettre_vers_nombre(texte_prep[i])
            y2 = lettre_vers_nombre(texte_prep[i + 1])
            
            # Multiplication par la matrice inverse
            x1 = (matrice_inverse[0][0] * y1 + matrice_inverse[0][1] * y2) % 26
            x2 = (matrice_inverse[1][0] * y1 + matrice_inverse[1][1] * y2) % 26
            
            # Convertir en lettres
            l1 = nombre_vers_lettre(x1)
            l2 = nombre_vers_lettre(x2)
            
            print(f"Paire chiffrée: {texte_prep[i]}{texte_prep[i+1]} → [{y1}, {y2}]")
            print(f"  X1 = {matrice_inverse[0][0]}×{y1} + {matrice_inverse[0][1]}×{y2} = {x1} → {l1}")
            print(f"  X2 = {matrice_inverse[1][0]}×{y1} + {matrice_inverse[1][1]}×{y2} = {x2} → {l2}")
            print()
            
            texte_clair += l1 + l2
    
    return texte_clair

def afficher_matrices_exemples():
    """Affiche quelques exemples de matrices valides"""
    print("Exemples de matrices valides (déterminant premier avec 26):")
    
    exemples = [
        [[9, 4], [5, 7]],    # det = 43 mod 26 = 17
        [[3, 2], [5, 7]],    # det = 11
        [[7, 8], [11, 11]],  # det = 1
        [[17, 17], [21, 18]], # det = 9
    ]
    
    for i, matrice in enumerate(exemples, 1):
        det = determinant_2x2(matrice)
        print(f"Matrice {i}: {matrice[0]}")
        print(f"           {matrice[1]}")
        print(f"  Déterminant: {det} (premier avec 26: {gcd(det, 26) == 1})")
        print()

def test_matrice_validite(matrice):
    """Teste si une matrice est valide pour Hill"""
    det = determinant_2x2(matrice)
    valide = gcd(det, 26) == 1
    
    print(f"Matrice: {matrice[0]}")
    print(f"         {matrice[1]}")
    print(f"Déterminant: {det}")
    print(f"PGCD({det}, 26) = {gcd(det, 26)}")
    print(f"Matrice valide: {'Oui' if valide else 'Non'}")
    
    if valide:
        inverse = inverse_matrice_2x2(matrice)
        print(f"Matrice inverse:")
        for row in inverse:
            print(f"  {row}")
    
    return valide

# Exemple d'utilisation
if __name__ == "__main__":
    print("=== Algorithme de Chiffrement de Hill ===\n")
    
    # Afficher des exemples de matrices
    afficher_matrices_exemples()
    
    print("="*50)
    
    # Exemple 1: Comme dans la leçon avec "HILL"
    print("Exemple 1 (comme dans la leçon):")
    texte = "HILL"
    matrice = [[9, 4], [5, 7]]
    
    print(f"Texte clair: {texte}")
    
    # Test de validité de la matrice
    if test_matrice_validite(matrice):
        print("\nChiffrement:")
        chiffre = chiffrement_hill_2x2(texte, matrice)
        if chiffre:
            print(f"Texte chiffré: {chiffre}")
            
            print("\nDéchiffrement pour vérification:")
            dechiffre = dechiffrement_hill_2x2(chiffre, matrice)
            print(f"Texte déchiffré: {dechiffre}")
    
    print("\n" + "="*50)
    
    # Exemple 2: Autre test
    print("Exemple 2:")
    texte2 = "CRYPTOGRAPHIE"
    matrice2 = [[3, 2], [5, 7]]
    
    print(f"Texte clair: {texte2}")
    
    if test_matrice_validite(matrice2):
        print("\nChiffrement:")
        chiffre2 = chiffrement_hill_2x2(texte2, matrice2)
        if chiffre2:
            print(f"Texte chiffré: {chiffre2}")
            
            print("\nDéchiffrement:")
            dechiffre2 = dechiffrement_hill_2x2(chiffre2, matrice2)
            print(f"Texte déchiffré: {dechiffre2}")
    
    print("\n" + "="*50)
    
    # Test interactif
    print("Test interactif:")
    try:
        texte_utilisateur = input("Entrez le texte à chiffrer: ").strip()
        if texte_utilisateur and any(c.isalpha() for c in texte_utilisateur):
            print("Entrez les éléments de la matrice 2x2:")
            a = int(input("Élément [0,0]: "))
            b = int(input("Élément [0,1]: "))
            c = int(input("Élément [1,0]: "))
            d = int(input("Élément [1,1]: "))
            
            matrice_utilisateur = [[a, b], [c, d]]
            
            if test_matrice_validite(matrice_utilisateur):
                print("\nChiffrement:")
                resultat = chiffrement_hill_2x2(texte_utilisateur, matrice_utilisateur)
                if resultat:
                    print(f"Résultat chiffré: {resultat}")
                    
                    verification = dechiffrement_hill_2x2(resultat, matrice_utilisateur)
                    print(f"Vérification: {verification}")
            else:
                print("Matrice non valide pour le chiffrement de Hill")
        else:
            print("Veuillez entrer un texte contenant au moins une lettre.")
    except (ValueError, EOFError):
        print("Test interactif ignoré (valeurs non valides ou pas d'entrée)")
    
    print("\nFin du programme.")
    