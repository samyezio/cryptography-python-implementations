
def rc4(key, plaintext):
    S = list(range(256))
    j = 0
    out = []

    for i in range(256):
        j = (j + S[i] + ord(key[i % len(key)])) % 256
        S[i], S[j] = S[j], S[i]

    i = j = 0
    for char in plaintext:
        i = (i + 1) % 256
        j = (j + S[i]) % 256
        S[i], S[j] = S[j], S[i]
        K = S[(S[i] + S[j]) % 256]
        out.append(chr(ord(char) ^ K))

    return ''.join(out)

key = input("RC4 - Entrez la clé : ")
message = input("RC4 - Entrez le message à chiffrer : ")
cipher = rc4(key, message)
print("Texte chiffré :", cipher)
print("Déchiffrement :", rc4(key, cipher))
