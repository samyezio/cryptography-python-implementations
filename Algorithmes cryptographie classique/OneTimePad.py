import secrets
import string

def generate_otp_key(length):
    """Génère une clé aléatoire de la même longueur que le message"""
    return ''.join(secrets.choice(string.ascii_uppercase) for _ in range(length))

def clean_text(text):
    """Nettoie le texte en ne gardant que les lettres et en majuscules"""
    return ''.join(c.upper() for c in text if c.isalpha())

def otp_encrypt(plaintext, key):
    """Chiffre un message en utilisant le masque jetable"""
    if len(plaintext) != len(key):
        raise ValueError("La clé doit avoir la même longueur que le message")
    
    ciphertext = []
    for p, k in zip(plaintext, key):
        # Conversion des lettres en nombres (A=0, B=1, ..., Z=25)
        p_num = ord(p.upper()) - ord('A')
        k_num = ord(k.upper()) - ord('A')
        # Chiffrement par addition modulo 26
        c_num = (p_num + k_num) % 26
        ciphertext.append(chr(c_num + ord('A')))
    
    return ''.join(ciphertext)

def otp_decrypt(ciphertext, key):
    """Déchiffre un message chiffré avec le masque jetable"""
    if len(ciphertext) != len(key):
        raise ValueError("La clé doit avoir la même longueur que le message chiffré")
    
    plaintext = []
    for c, k in zip(ciphertext, key):
        # Conversion des lettres en nombres
        c_num = ord(c.upper()) - ord('A')
        k_num = ord(k.upper()) - ord('A')
        # Déchiffrement par soustraction modulo 26
        p_num = (c_num - k_num) % 26
        plaintext.append(chr(p_num + ord('A')))
    
    return ''.join(plaintext)

def main():
    print("=== Masque Jetable (One Time Pad) ===")
    print("1. Chiffrer un message")
    print("2. Déchiffrer un message")
    print("3. Quitter")
    
    while True:
        choice = input("\nChoisissez une option (1-3): ")
        
        if choice == '1':
            # Saisie du message clair
            plaintext = input("Entrez le message à chiffrer: ")
            cleaned_text = clean_text(plaintext)
            
            if not cleaned_text:
                print("Erreur: Le message ne contient pas de lettres valides.")
                continue
            
            print(f"Message nettoyé: {cleaned_text} (longueur: {len(cleaned_text)})")
            
            # Génération de la clé
            key = generate_otp_key(len(cleaned_text))
            print(f"Clé générée: {key}")
            
            # Chiffrement
            encrypted = otp_encrypt(cleaned_text, key)
            print(f"\nRésultats:")
            print(f"Message clair: {cleaned_text}")
            print(f"Clé OTP: {key}")
            print(f"Message chiffré: {encrypted}")
            
            # Option pour sauvegarder
            save = input("\nVoulez-vous sauvegarder la clé dans un fichier? (o/n): ")
            if save.lower() == 'o':
                with open("otp_key.txt", "w") as f:
                    f.write(key)
                print("Clé sauvegardée dans otp_key.txt")
        
        elif choice == '2':
            # Saisie du message chiffré
            ciphertext = input("Entrez le message à déchiffrer: ").upper()
            if not all(c.isalpha() for c in ciphertext):
                print("Erreur: Le message chiffré ne doit contenir que des lettres.")
                continue
            
            # Saisie de la clé
            key = input("Entrez la clé OTP: ").upper()
            if len(key) != len(ciphertext):
                print(f"Erreur: La clé doit avoir la même longueur que le message ({len(ciphertext)} caractères).")
                continue
            
            # Déchiffrement
            try:
                decrypted = otp_decrypt(ciphertext, key)
                print(f"\nMessage déchiffré: {decrypted}")
            except ValueError as e:
                print(f"Erreur: {e}")
        
        elif choice == '3':
            print("Au revoir!")
            break
        
        else:
            print("Option invalide. Veuillez choisir 1, 2 ou 3.")

if __name__ == "__main__":
    main()
    
    