import random
from hashlib import sha256

# -----------------------------
# 1. Choix des paramètres globaux
# -----------------------------

def is_prime(p):
    if p <= 1:
        return False
    for i in range(2, int(p**0.5)+1):
        if p % i == 0:
            return False
    return True

def generate_large_prime():
    while True:
        p = random.randint(1000, 5000)
        if is_prime(p):
            return p

# -----------------------------
# 2. Génération des clés
# -----------------------------

def generate_keys():
    p = generate_large_prime()       # grand nombre premier
    g = random.randint(2, p - 2)     # générateur g dans [2, p-2]

    x = random.randint(1, p - 2)     # clé privée x
    y = pow(g, x, p)                 # clé publique y = g^x mod p

    return (p, g, y), x              # retourne (clé publique, clé privée)

# -----------------------------
# 3. Fonction de hachage du message
# -----------------------------

def hash_message(message):
    h = sha256()
    h.update(message.encode())
    return int(h.hexdigest(), 16)

# -----------------------------
# 4. Signature du message
# -----------------------------

def sign_message(message, private_key, public_params):
    p, g, y = public_params
    x = private_key
    h = hash_message(message)

    while True:
        k = random.randint(1, p - 2)
        if gcd(k, p - 1) == 1:
            break

    r = pow(g, k, p)
    k_inv = modinv(k, p - 1)
    s = (k_inv * (h - x * r)) % (p - 1)

    return (r, s)

# -----------------------------
# 5. Vérification de la signature
# -----------------------------

def verify_signature(message, signature, public_params):
    p, g, y = public_params
    r, s = signature
    h = hash_message(message)

    if not (0 < r < p):
        return False

    v1 = (pow(y, r, p) * pow(r, s, p)) % p
    v2 = pow(g, h, p)

    return v1 == v2

# -----------------------------
# 6. Fonctions utilitaires
# -----------------------------

def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def modinv(a, m):
    # Inverse modulaire : a⁻¹ mod m
    g, x, _ = extended_gcd(a, m)
    if g != 1:
        raise Exception('Inverse modulaire inexistant')
    return x % m

def extended_gcd(a, b):
    if b == 0:
        return (a, 1, 0)
    else:
        g, x, y = extended_gcd(b, a % b)
        return (g, y, x - (a // b) * y)

# -----------------------------
# 7. Exemple d'utilisation
# -----------------------------

if __name__ == "__main__":
    message = "Bonjour, ceci est un message signé !"

    public_key, private_key = generate_keys()
    signature = sign_message(message, private_key, public_key)

    print("Message:", message)
    print("Clé publique:", public_key)
    print("Signature: (r = {}, s = {})".format(signature[0], signature[1]))

    valid = verify_signature(message, signature, public_key)
    print("Signature valide ?", valid)
