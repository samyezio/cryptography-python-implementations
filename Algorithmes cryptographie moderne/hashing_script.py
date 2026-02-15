
import hashlib

def hacher_message(message, algo='sha256'):
    if algo == 'sha256':
        return hashlib.sha256(message.encode()).hexdigest()
    elif algo == 'md5':
        return hashlib.md5(message.encode()).hexdigest()
    else:
        raise ValueError("Algorithme non supporté")

if __name__ == "__main__":
    msg = input("Entrez un message : ")
    print("SHA-256 :", hacher_message(msg, 'sha256'))
    print("MD5     :", hacher_message(msg, 'md5'))
