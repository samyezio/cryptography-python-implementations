
import hmac
import hashlib

cle = b'secretkey123'
message = input("Entrez le message : ")

hmac_result = hmac.new(cle, message.encode(), hashlib.sha256).hexdigest()
print("HMAC (SHA-256) :", hmac_result)
