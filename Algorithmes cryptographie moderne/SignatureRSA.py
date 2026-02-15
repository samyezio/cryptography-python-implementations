import hashlib
import random
from math import gcd

def est_premier(n, k=40):
    """Test de primalité de Miller-Rabin pour vérifier si n est premier"""
    if n == 2 or n == 3:
        return True
    if n <= 1 or n % 2 == 0:
        return False
    
    # Trouver r et s tels que n-1 = 2^r * s où s est impair
    s, r = 0, n - 1
    while r % 2 == 0:
        s += 1
        r //= 2
    
    # Réaliser k tests
    for _ in range(k):
        a = random.randrange(2, n - 1)
        x = pow(a, r, n)
        if x != 1 and x != n - 1:
            j = 1
            while j < s and x != n - 1:
                x = pow(x, 2, n)
                if x == 1:
                    return False
                j += 1
            if x != n - 1:
                return False
    return True

def generer_premier(bits):
    """Génère un nombre premier aléatoire de longueur bits"""
    while True:
        p = random.getrandbits(bits)
        if p % 2 == 0:  # Assurons-nous que p est impair
            p += 1
        if est_premier(p):
            return p

def generer_cles_RSA(bits=1024):
    """Génère une paire de clés RSA (publique, privée)"""
    # Générer deux nombres premiers p et q
    p = generer_premier(bits // 2)
    q = generer_premier(bits // 2)
    
    n = p * q
    phi = (p - 1) * (q - 1)
    
    # Trouver e tel que e soit premier avec phi(n)
    e = 65537  # Valeur commune pour e (2^16 + 1)
    
    # Calculer d tel que (d * e) % phi = 1
    d = pow(e, -1, phi)
    
    # Clé publique (e, n), clé privée (d, n)
    return ((e, n), (d, n))

def calculer_hash(message):
    """Calcule le hachage SHA-256 du message"""
    if isinstance(message, str):
        message = message.encode('utf-8')
    return int.from_bytes(hashlib.sha256(message).digest(), byteorder='big')

def signer_message(message, cle_privee):
    """Signe un message avec la clé privée RSA
    
    Comme indiqué dans le cours: S = H(M)^d mod n
    """
    d, n = cle_privee
    h = calculer_hash(message)
    # Signature = H(M)^d mod n
    signature = pow(h, d, n)
    return signature

def verifier_signature(message, signature, cle_publique):
    """Vérifie une signature RSA
    
    Comme indiqué dans le cours: H(M) = S^e mod n
    """
    e, n = cle_publique
    h = calculer_hash(message)
    # Hachage calculé à partir de la signature: S^e mod n
    h_from_signature = pow(signature, e, n)
    # Si les hachages correspondent, la signature est valide
    return h == h_from_signature

# Programme principal pour démontrer le fonctionnement
if __name__ == "__main__":
    # Exemple d'utilisation
    print("Génération des clés RSA...")
    cle_publique, cle_privee = generer_cles_RSA(bits=1024)
    print(f"Clé publique (e, n): ({cle_publique[0]}, {cle_publique[1]})")
    print(f"Clé privée (d, n): ({cle_privee[0]}, {cle_privee[1]})")
    
    # Message à signer
    message = "Ceci est un message important qui doit être signé"
    print(f"\nMessage à signer: {message}")
    
    # Signature du message
    signature = signer_message(message, cle_privee)
    print(f"\nSignature (valeur numérique): {signature}")
    
    # Vérification de la signature
    valide = verifier_signature(message, signature, cle_publique)
    print(f"\nVérification de la signature: {'Valide' if valide else 'Invalide'}")
    
    # Démonstration avec un message modifié
    message_modifie = message + " - avec modification"
    print(f"\nMessage modifié: {message_modifie}")
    valide_modifie = verifier_signature(message_modifie, signature, cle_publique)
    print(f"Vérification de la signature avec le message modifié: {'Valide' if valide_modifie else 'Invalide'}")
    