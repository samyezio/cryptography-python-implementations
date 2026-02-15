
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

# Simule un secret partagé (clé symétrique après échange de clé)
session_key = get_random_bytes(16)

message = input("Entrez le message à envoyer : ").encode()

# Côté client : chiffrement
cipher = AES.new(session_key, AES.MODE_CBC)
ciphertext = cipher.encrypt(pad(message, AES.block_size))
iv = cipher.iv
print("Message chiffré envoyé :", ciphertext.hex())

# Côté serveur : déchiffrement
decipher = AES.new(session_key, AES.MODE_CBC, iv)
decrypted = unpad(decipher.decrypt(ciphertext), AES.block_size)
print("Message reçu déchiffré :", decrypted.decode())
