import random

def est_premier(n):
    if n <= 1:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

def est_generateur(g, p):
    resultats = set()
    for k in range(1, p):
        val = pow(g, k, p)
        if val in resultats:
            return False
        resultats.add(val)
    return len(resultats) == p - 1

print("Bienvenue sur le chiffrement ElGamal\n")

# --- Choix de p ---
while True:
    try:
        p = int(input("Veuillez entrer un nombre premier p : "))
        if est_premier(p):
            break
        else:
            print("Erreur : p doit être un nombre premier.")
    except ValueError:
        print("Erreur : veuillez entrer un nombre entier.")

# --- Choix de g ---
while True:
    try:
        g = int(input(f"Veuillez entrer un générateur g (entre 2 et {p-2}) : "))
        if 2 <= g <= p - 2:
            if est_generateur(g, p):
                print(f"{g} est un générateur valide modulo {p}.")
                break
            else:
                print("Ce g n'est pas un générateur modulo p. Essayez-en un autre.")
        else:
            print(f"g doit être entre 2 et {p-2}.")
    except ValueError:
        print("Erreur : veuillez entrer un nombre entier.")

# --- Clé privée s ---
while True:
    try:
        s = int(input(f"Veuillez entrer s (entre 2 et {p - 2}) : "))
        if 2 <= s <= p - 2:
            break
        else:
            print(f"s doit être entre 2 et {p - 2}.")
    except ValueError:
        print("Erreur : veuillez entrer un nombre entier.")

# --- Calcul de la clé publique ---
y = pow(g, s, p)
print("\nClés générées :")
print(f"Clé publique : (p = {p}, g = {g}, y = {y})")
print(f"Clé privée : s = {s}")

# --- Message à chiffrer ---
while True:
    try:
        m = int(input("\nEntrez le message (entier < p) à chiffrer : "))
        if 0 < m < p:
            break
        else:
            print("Le message doit être un entier strictement positif et < p.")
    except ValueError:
        print("Veuillez entrer un nombre entier.")

# --- Chiffrement ---
k = random.randint(2, p - 2)
a = pow(g, k, p)
b = (m * pow(y, k, p)) % p

print(f"\n🔒 Chiffrement terminé avec k = {k}")
print(f"Message chiffré : (a = {a}, b = {b})")

# --- Déchiffrement ---
s_inv = pow(a, p - 1 - s, p)
m_dechiffre = (b * s_inv) % p

print(f"\n🔓 Déchiffrement : message = {m_dechiffre}")
