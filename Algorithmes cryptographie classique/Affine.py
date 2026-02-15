def pgcd_etendu(a, b):
    """
    Algorithme d'Euclide étendu pour trouver l'inverse modulaire
    Retourne (gcd, x, y) tel que a*x + b*y = gcd(a, b)
    """
    if a == 0:
        return b, 0, 1
    
    gcd, x1, y1 = pgcd_etendu(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    
    return gcd, x, y

def inverse_modulaire(a, m):
    """
    Trouve l'inverse modulaire de a modulo m
    Retourne None si l'inverse n'existe pas
    """
    gcd, x, y = pgcd_etendu(a, m)
    if gcd != 1:
        return None  # L'inverse n'existe pas
    return (x % m + m) % m

def lettre_vers_nombre(lettre):
    """Convertit une lettre en nombre (A=0, B=1, ..., Z=25)"""
    return ord(lettre.upper()) - ord('A')

def nombre_vers_lettre(nombre):
    """Convertit un nombre en lettre (0=A, 1=B, ..., 25=Z)"""
    return chr(nombre + ord('A'))

def chiffrement_affine(texte_clair, a, b):
    """
    Chiffre un texte avec l'algorithme affine
    Formule: y = (ax + b) mod 26
    
    Args:
        texte_clair: le texte à chiffrer
        a: premier paramètre (doit être premier avec 26)
        b: second paramètre (décalage)
    
    Returns:
        texte chiffré ou None si 'a' n'est pas valide
    """
    # Vérifier que 'a' est premier avec 26
    if pgcd_etendu(a, 26)[0] != 1:
        print(f"Erreur: a={a} n'est pas premier avec 26")
        print("Valeurs valides pour a: 1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25")
        return None
    
    texte_chiffre = ""
    
    for char in texte_clair.upper():
        if char.isalpha():
            x = lettre_vers_nombre(char)
            y = (a * x + b) % 26
            texte_chiffre += nombre_vers_lettre(y)
        else:
            texte_chiffre += char  # Garder les espaces et autres caractères
    
    return texte_chiffre

def dechiffrement_affine(texte_chiffre, a, b):
    """
    Déchiffre un texte avec l'algorithme affine
    Formule: x = (y - b) * a' mod 26
    où a' est l'inverse modulaire de a
    
    Args:
        texte_chiffre: le texte à déchiffrer
        a: premier paramètre (doit être premier avec 26)
        b: second paramètre (décalage)
    
    Returns:
        texte déchiffré ou None si 'a' n'est pas valide
    """
    # Vérifier que 'a' est premier avec 26
    if pgcd_etendu(a, 26)[0] != 1:
        print(f"Erreur: a={a} n'est pas premier avec 26")
        return None
    
    # Calculer l'inverse de a modulo 26
    a_inverse = inverse_modulaire(a, 26)
    if a_inverse is None:
        print(f"Impossible de trouver l'inverse de {a} modulo 26")
        return None
    
    texte_clair = ""
    
    for char in texte_chiffre.upper():
        if char.isalpha():
            y = lettre_vers_nombre(char)
            x = ((y - b) * a_inverse) % 26
            texte_clair += nombre_vers_lettre(x)
        else:
            texte_clair += char  # Garder les espaces et autres caractères
    
    return texte_clair

def afficher_valeurs_valides():
    """Affiche les valeurs valides pour le paramètre 'a'"""
    valeurs_valides = []
    for i in range(1, 26):
        if pgcd_etendu(i, 26)[0] == 1:
            valeurs_valides.append(i)
    
    print("Valeurs valides pour a (premières avec 26):")
    print(valeurs_valides)
    print(f"Nombre total de valeurs valides pour a: {len(valeurs_valides)}")
    print("Valeurs possibles pour b: 0 à 25 (26 valeurs)")
    print(f"Nombre total de clés possibles: {len(valeurs_valides)} × 26 = {len(valeurs_valides) * 26}")

# Exemple d'utilisation comme dans la leçon
if __name__ == "__main__":
    print("=== Algorithme de Chiffrement Affine ===\n")
    
    # Afficher les valeurs valides
    afficher_valeurs_valides()
    print()
    
    # Exemple 1: Chiffrement de "ECOLE" avec a=17, b=3
    print("Exemple 1 (comme dans la leçon):")
    texte = "ECOLE"
    a, b = 17, 3
    
    print(f"Texte clair: {texte}")
    print(f"Paramètres: a={a}, b={b}")
    
    # Calcul détaillé pour la première lettre
    print("Calcul détaillé:")
    for i, lettre in enumerate(texte):
        x = lettre_vers_nombre(lettre)
        y = (a * x + b) % 26
        lettre_chiffree = nombre_vers_lettre(y)
        print(f"  {lettre} → {x} → ({a}×{x}+{b}) mod 26 → {(a*x+b)} mod 26 → {y} → {lettre_chiffree}")
    
    chiffre = chiffrement_affine(texte, a, b)
    if chiffre:
        print(f"Texte chiffré: {chiffre}")
        
        # Déchiffrement pour vérification
        dechiffre = dechiffrement_affine(chiffre, a, b)
        print(f"Déchiffrement: {dechiffre}")
    
    print("\n" + "="*50)
    
    # Exemple 2: Déchiffrement de "NZGAK" avec a=7, b=3
    print("Exemple 2 (déchiffrement):")
    texte_chiffre = "NZGAK"
    a, b = 7, 3
    
    print(f"Texte chiffré: {texte_chiffre}")
    print(f"Paramètres: a={a}, b={b}")
    
    # Calculer l'inverse de a=7 modulo 26
    a_inverse = inverse_modulaire(a, 26)
    print(f"Inverse de a=7 modulo 26: {a_inverse}")
    
    dechiffre = dechiffrement_affine(texte_chiffre, a, b)
    if dechiffre:
        print(f"Texte déchiffré: {dechiffre}")
    
    print("\n" + "="*50)
    
    # Exemple interactif
    print("Test interactif:")
    try:
        texte_utilisateur = input("Entrez le texte à chiffrer (lettres uniquement): ").strip()
        if texte_utilisateur and any(c.isalpha() for c in texte_utilisateur):
            a_utilisateur = int(input("Entrez la valeur de a (1,3,5,7,9,11,15,17,19,21,23,25): "))
            b_utilisateur = int(input("Entrez la valeur de b (0-25): "))
            
            resultat = chiffrement_affine(texte_utilisateur, a_utilisateur, b_utilisateur)
            if resultat:
                print(f"Résultat chiffré: {resultat}")
                
                # Vérification par déchiffrement
                verification = dechiffrement_affine(resultat, a_utilisateur, b_utilisateur)
                print(f"Vérification (déchiffrement): {verification}")
        else:
            print("Veuillez entrer un texte contenant au moins une lettre.")
    except (ValueError, EOFError):
        print("Test interactif ignoré (valeurs non valides ou pas d'entrée)")
    
    print("\nFin du programme.")

     