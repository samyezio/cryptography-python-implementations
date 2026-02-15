def creer_tableau_playfair(cle):
    """
    Crée le tableau 5x5 de Playfair avec la clé donnée
    Supprime les doublons de la clé et complète avec le reste de l'alphabet
    J et I partagent la même case (J remplacé par I)
    """
    # Nettoyer la clé : majuscules, lettres seulement, pas de doublons
    cle_nettoyee = ""
    for char in cle.upper():
        if char.isalpha() and char not in cle_nettoyee:
            # Remplacer J par I
            if char == 'J':
                char = 'I'
            cle_nettoyee += char
    
    # Alphabet sans J (J remplacé par I)
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    
    # Construire la séquence complète
    sequence = cle_nettoyee
    for char in alphabet:
        if char not in sequence:
            sequence += char
    
    # Créer le tableau 5x5
    tableau = []
    for i in range(5):
        ligne = []
        for j in range(5):
            ligne.append(sequence[i * 5 + j])
        tableau.append(ligne)
    
    return tableau

def afficher_tableau(tableau):
    """Affiche le tableau de Playfair de manière formatée"""
    print("Tableau de Playfair:")
    for ligne in tableau:
        print("  " + " ".join(ligne))
    print()

def trouver_position(tableau, lettre):
    """Trouve la position (ligne, colonne) d'une lettre dans le tableau"""
    # Remplacer J par I
    if lettre == 'J':
        lettre = 'I'
    
    for i in range(5):
        for j in range(5):
            if tableau[i][j] == lettre:
                return i, j
    return None

def preparer_texte_playfair(texte):
    """
    Prépare le texte pour Playfair :
    - Supprime les espaces et caractères non alphabétiques
    - Met en majuscules
    - Remplace J par I
    - Sépare les lettres identiques consécutives avec X
    - Ajoute X à la fin si nombre impair de lettres
    """
    # Nettoyer le texte
    texte_clean = ""
    for char in texte.upper():
        if char.isalpha():
            if char == 'J':
                char = 'I'
            texte_clean += char
    
    # Séparer les lettres identiques avec X
    texte_prepare = ""
    i = 0
    while i < len(texte_clean):
        texte_prepare += texte_clean[i]
        
        # Si ce n'est pas la dernière lettre et qu'elle est identique à la suivante
        if i + 1 < len(texte_clean) and texte_clean[i] == texte_clean[i + 1]:
            texte_prepare += 'X'
        
        i += 1
    
    # Ajouter X à la fin si nombre impair
    if len(texte_prepare) % 2 != 0:
        texte_prepare += 'X'
    
    return texte_prepare

def chiffrer_paire_playfair(tableau, lettre1, lettre2):
    """
    Chiffre une paire de lettres selon les règles de Playfair
    """
    pos1 = trouver_position(tableau, lettre1)
    pos2 = trouver_position(tableau, lettre2)
    
    if pos1 is None or pos2 is None:
        return lettre1, lettre2  # Erreur, retourner les lettres originales
    
    ligne1, col1 = pos1
    ligne2, col2 = pos2
    
    # Règle 1: Même ligne - décalage circulaire à droite
    if ligne1 == ligne2:
        nouvelle_col1 = (col1 + 1) % 5
        nouvelle_col2 = (col2 + 1) % 5
        return tableau[ligne1][nouvelle_col1], tableau[ligne2][nouvelle_col2]
    
    # Règle 2: Même colonne - décalage circulaire vers le bas
    elif col1 == col2:
        nouvelle_ligne1 = (ligne1 + 1) % 5
        nouvelle_ligne2 = (ligne2 + 1) % 5
        return tableau[nouvelle_ligne1][col1], tableau[nouvelle_ligne2][col2]
    
    # Règle 3: Rectangle - échange des colonnes
    else:
        return tableau[ligne1][col2], tableau[ligne2][col1]

def dechiffrer_paire_playfair(tableau, lettre1, lettre2):
    """
    Déchiffre une paire de lettres selon les règles inverses de Playfair
    """
    pos1 = trouver_position(tableau, lettre1)
    pos2 = trouver_position(tableau, lettre2)
    
    if pos1 is None or pos2 is None:
        return lettre1, lettre2  # Erreur, retourner les lettres originales
    
    ligne1, col1 = pos1
    ligne2, col2 = pos2
    
    # Règle 1: Même ligne - décalage circulaire à gauche
    if ligne1 == ligne2:
        nouvelle_col1 = (col1 - 1) % 5
        nouvelle_col2 = (col2 - 1) % 5
        return tableau[ligne1][nouvelle_col1], tableau[ligne2][nouvelle_col2]
    
    # Règle 2: Même colonne - décalage circulaire vers le haut
    elif col1 == col2:
        nouvelle_ligne1 = (ligne1 - 1) % 5
        nouvelle_ligne2 = (ligne2 - 1) % 5
        return tableau[nouvelle_ligne1][col1], tableau[nouvelle_ligne2][col2]
    
    # Règle 3: Rectangle - échange des colonnes (même chose qu'au chiffrement)
    else:
        return tableau[ligne1][col2], tableau[ligne2][col1]

def chiffrement_playfair(texte_clair, cle):
    """
    Chiffre un texte avec l'algorithme de Playfair
    """
    # Créer le tableau
    tableau = creer_tableau_playfair(cle)
    afficher_tableau(tableau)
    
    # Préparer le texte
    texte_prepare = preparer_texte_playfair(texte_clair)
    print(f"Texte préparé: {texte_prepare}")
    
    # Chiffrer par paires
    texte_chiffre = ""
    print("\nChiffrement par paires:")
    
    for i in range(0, len(texte_prepare), 2):
        lettre1 = texte_prepare[i]
        lettre2 = texte_prepare[i + 1]
        
        # Trouver les positions
        pos1 = trouver_position(tableau, lettre1)
        pos2 = trouver_position(tableau, lettre2)
        
        # Chiffrer la paire
        chiffre1, chiffre2 = chiffrer_paire_playfair(tableau, lettre1, lettre2)
        
        # Déterminer la règle appliquée
        ligne1, col1 = pos1
        ligne2, col2 = pos2
        
        if ligne1 == ligne2:
            regle = "même ligne → décalage droite"
        elif col1 == col2:
            regle = "même colonne → décalage bas"
        else:
            regle = "rectangle → échange colonnes"
        
        print(f"  {lettre1}{lettre2} → {chiffre1}{chiffre2} ({regle})")
        texte_chiffre += chiffre1 + chiffre2
    
    return texte_chiffre

def dechiffrement_playfair(texte_chiffre, cle):
    """
    Déchiffre un texte avec l'algorithme de Playfair
    """
    # Créer le tableau
    tableau = creer_tableau_playfair(cle)
    
    # Préparer le texte chiffré
    texte_prepare = preparer_texte_playfair(texte_chiffre)
    
    # Déchiffrer par paires
    texte_clair = ""
    print("\nDéchiffrement par paires:")
    
    for i in range(0, len(texte_prepare), 2):
        lettre1 = texte_prepare[i]
        lettre2 = texte_prepare[i + 1]
        
        # Trouver les positions
        pos1 = trouver_position(tableau, lettre1)
        pos2 = trouver_position(tableau, lettre2)
        
        # Déchiffrer la paire
        clair1, clair2 = dechiffrer_paire_playfair(tableau, lettre1, lettre2)
        
        # Déterminer la règle appliquée
        ligne1, col1 = pos1
        ligne2, col2 = pos2
        
        if ligne1 == ligne2:
            regle = "même ligne → décalage gauche"
        elif col1 == col2:
            regle = "même colonne → décalage haut"
        else:
            regle = "rectangle → échange colonnes"
        
        print(f"  {lettre1}{lettre2} → {clair1}{clair2} ({regle})")
        texte_clair += clair1 + clair2
    
    return texte_clair

def exemple_cours():
    """Reproduit l'exemple du cours avec 'MAGICSQUARES' et clé 'test playfair'"""
    print("=== Exemple du cours ===")
    print("Clé: 'test playfair'")
    print("Texte clair: MAGICSQUARES")
    print()
    
    resultat = chiffrement_playfair("MAGICSQUARES", "test playfair")
    print(f"\nTexte chiffré: {resultat}")
    
    # Vérification par déchiffrement
    print("\n=== Vérification par déchiffrement ===")
    verification = dechiffrement_playfair(resultat, "test playfair")
    print(f"Texte déchiffré: {verification}")
    
    return resultat

def test_interactif():
    """Test interactif pour essayer ses propres exemples"""
    print("\n" + "="*50)
    print("=== Test interactif ===")
    
    try:
        texte = input("Entrez le texte à chiffrer: ").strip()
        if not texte:
            print("Texte vide, test annulé.")
            return
        
        cle = input("Entrez la clé: ").strip()
        if not cle:
            print("Clé vide, test annulé.")
            return
        
        print(f"\nTexte clair: {texte}")
        print(f"Clé: {cle}")
        print()
        
        # Chiffrement
        chiffre = chiffrement_playfair(texte, cle)
        print(f"\nTexte chiffré: {chiffre}")
        
        # Déchiffrement pour vérification
        print("\n=== Vérification ===")
        dechiffre = dechiffrement_playfair(chiffre, cle)
        print(f"Texte déchiffré: {dechiffre}")
        
    except (EOFError, KeyboardInterrupt):
        print("\nTest interactif annulé.")

# Programme principal
if __name__ == "__main__":
    print("=== Algorithme de Chiffrement de Playfair ===\n")
    
    # Exemple du cours
    exemple_cours()
    
    # Autres exemples
    print("\n" + "="*50)
    print("=== Autres exemples ===")
    
    # Exemple simple
    print("\nExemple 2:")
    print("Clé: 'SECRET'")
    print("Texte: 'HELLO WORLD'")
    print()
    
    resultat2 = chiffrement_playfair("HELLO WORLD", "SECRET")
    print(f"Texte chiffré: {resultat2}")
    
    verification2 = dechiffrement_playfair(resultat2, "SECRET")
    print(f"Vérification: {verification2}")
    
    # Test avec des lettres répétées
    print("\nExemple 3 (lettres répétées):")
    print("Clé: 'KEYWORD'")
    print("Texte: 'BALLOON'")
    print()
    
    resultat3 = chiffrement_playfair("BALLOON", "KEYWORD")
    print(f"Texte chiffré: {resultat3}")
    
    verification3 = dechiffrement_playfair(resultat3, "KEYWORD")
    print(f"Vérification: {verification3}")
    
    # Test interactif
    test_interactif()
    
    print("\nFin du programme.")
    