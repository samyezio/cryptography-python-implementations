from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad

key = b"Alouache"  # Cle de 8 octets (64 bits)
message = b"Message secret"  # Message a chiffrer

# Initialisation du chiffreur DES en mode ECB
cipher = DES.new(key, DES.MODE_ECB)

# Chiffrement avec padding (car message peut ne pas etre un multiple de 8 octets)
ciphertext = cipher.encrypt(pad(message, 8))
print("Message chiffre (hex) :", ciphertext.hex())

# Dechiffrement
decrypted = unpad(cipher.decrypt(ciphertext), 8)
print("Message dechiffre :", decrypted.decode())
