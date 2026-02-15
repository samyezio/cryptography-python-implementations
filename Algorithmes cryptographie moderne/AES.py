from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes

def demo_chiffrement_aes():
    # Generation de la cle
    key = get_random_bytes(16)
    print(f"Cle generee (hex): {key.hex()}")
    
    # Message a chiffrer
    message = b"Message secret tres confidentiel"
    print(f"\nMessage original: {message.decode()}")
    
    # Chiffrement
    cipher = AES.new(key, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(message, AES.block_size))
    iv = cipher.iv
    print(f"\nChiffrement:")
    print(f"IV (hex): {iv.hex()}")
    print(f"Message chiffre (hex): {ciphertext.hex()}")
    
    # Dechiffrement
    decipher = AES.new(key, AES.MODE_CBC, iv=iv)
    plaintext = unpad(decipher.decrypt(ciphertext), AES.block_size)
    print(f"\nDechiffrement:")
    print(f"Message dechiffre: {plaintext.decode()}")
    
    # Verification
    if plaintext == message:
        print("\nSucces: Le message dechiffre correspond a l'original!")
    else:
        print("\nErreur: Le message dechiffre ne correspond pas!")

if __name__ == "__main__":
    demo_chiffrement_aes()