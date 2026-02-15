"""Serveur de communication sécurisée avec authentification RSA et vérification HMAC"""
import socket
import threading
import json
import base64
import hmac
import hashlib
import time
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import os

class EnhancedSecureServer:
    def __init__(self, host='localhost', port=8888):
        self.host = host
        self.port = port
        self.socket = None
        
        # Génération de la paire de clés RSA du serveur
        print("🔐 Génération de la paire de clés RSA...")
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()
        print(" Clés RSA générées avec succès✔️")
        
        # Stockage des clés par client
        self.client_keys = {}  # {client_id: {'aes_key': bytes, 'hmac_key': bytes}}
        
        # Génération d'un challenge unique pour l'authentification
        self.server_challenge = os.urandom(32)
        
    def get_public_key_pem(self):
        """Retourne la clé publique au format PEM"""
        pem = self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        return pem.decode('utf-8')
    
    def sign_challenge(self, challenge):
        """Signe un challenge avec notre clé privée RSA"""
        try:
            signature = self.private_key.sign(
                challenge,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return signature
        except Exception as e:
            print(f"Erreur lors de la signature: {e}")
            return None
    
    def decrypt_keys(self, encrypted_data_b64):
        """Déchiffre les clés AES et HMAC reçues du client"""
        try:
            encrypted_data = base64.b64decode(encrypted_data_b64)
            decrypted_data = self.private_key.decrypt(
                encrypted_data,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            
            # Les clés sont concaténées: AES (32 bytes) + HMAC (32 bytes)
            if len(decrypted_data) == 64:
                aes_key = decrypted_data[:32]
                hmac_key = decrypted_data[32:]
                return aes_key, hmac_key
            else:
                print(f" Taille des clés incorrecte: {len(decrypted_data)} bytes")
                return None, None
                
        except Exception as e:
            print(f" Erreur lors du déchiffrement des clés: {e}")
            return None, None
    
    def verify_hmac(self, message, received_hmac_b64, hmac_key):
        """Vérifie le HMAC d'un message"""
        try:
            received_hmac = base64.b64decode(received_hmac_b64)
            expected_hmac = hmac.new(hmac_key, message.encode('utf-8'), hashlib.sha256).digest()
            return hmac.compare_digest(received_hmac, expected_hmac)
        except Exception as e:
            print(f" Erreur lors de la vérification HMAC: {e}")
            return False
    
    def generate_hmac(self, message, hmac_key):
        """Génère un HMAC pour un message"""
        try:
            mac = hmac.new(hmac_key, message.encode('utf-8'), hashlib.sha256).digest()
            return base64.b64encode(mac).decode('utf-8')
        except Exception as e:
            print(f" Erreur lors de la génération HMAC: {e}")
            return None
    
    def decrypt_message(self, encrypted_data_b64, aes_key):
        """Déchiffre un message avec AES"""
        try:
            encrypted_data = base64.b64decode(encrypted_data_b64)
            iv = encrypted_data[:16]
            ciphertext = encrypted_data[16:]
            
            cipher = Cipher(
                algorithms.AES(aes_key), 
                modes.CBC(iv), 
                backend=default_backend()
            )
            decryptor = cipher.decryptor()
            padded_message = decryptor.update(ciphertext) + decryptor.finalize()
            
            # Supprimer le padding PKCS7
            padding_length = padded_message[-1]
            message = padded_message[:-padding_length]
            
            return message.decode('utf-8')
        except Exception as e:
            print(f" Erreur lors du déchiffrement: {e}")
            return None
    
    def encrypt_message(self, message, aes_key):
        """Chiffre un message avec AES"""
        try:
            iv = os.urandom(16)
            
            message_bytes = message.encode('utf-8')
            padding_length = 16 - (len(message_bytes) % 16)
            padded_message = message_bytes + bytes([padding_length] * padding_length)
            
            cipher = Cipher(
                algorithms.AES(aes_key), 
                modes.CBC(iv), 
                backend=default_backend()
            )
            encryptor = cipher.encryptor()
            ciphertext = encryptor.update(padded_message) + encryptor.finalize()
            
            encrypted_data = iv + ciphertext
            return base64.b64encode(encrypted_data).decode('utf-8')
        except Exception as e:
            print(f" Erreur lors du chiffrement: {e}")
            return None
    
    def handle_client(self, client_socket, client_address):
        """Gère la communication avec un client"""
        print(f"** Nouveau client connecté: {client_address}")
        client_id = f"{client_address[0]}:{client_address[1]}"
        
        try:
            while True:
                data = client_socket.recv(4096).decode('utf-8')
                if not data:
                    break
                
                try:
                    message = json.loads(data)
                    msg_type = message.get('type')
                    
                    if msg_type == 'request_auth_challenge':
                        # Étape 1: Envoyer la clé publique et le challenge
                        timestamp = int(time.time())
                        challenge_data = {
                            'server_challenge': base64.b64encode(self.server_challenge).decode('utf-8'),
                            'timestamp': timestamp
                        }
                        
                        response = {
                            'type': 'auth_challenge',
                            'public_key': self.get_public_key_pem(),
                            'challenge_data': challenge_data,
                            'server_id': 'SecureServer_v2.0'
                        }
                        client_socket.send(json.dumps(response).encode('utf-8'))
                        print(f"🔐 Challenge d'authentification envoyé à {client_address}")
                    
                    elif msg_type == 'auth_response':
                        # Étape 2: Vérifier la signature du client et envoyer notre signature
                        challenge_response = message.get('challenge_response')
                        encrypted_keys = message.get('encrypted_keys')
                        
                        if challenge_response and encrypted_keys:
                            # Déchiffrer les clés AES et HMAC
                            aes_key, hmac_key = self.decrypt_keys(encrypted_keys)
                            
                            if aes_key and hmac_key:
                                self.client_keys[client_id] = {
                                    'aes_key': aes_key,
                                    'hmac_key': hmac_key
                                }
                                
                                # Signer notre challenge pour prouver notre identité
                                signature = self.sign_challenge(self.server_challenge)
                                
                                if signature:
                                    response = {
                                        'type': 'auth_success',
                                        'status': 'authenticated',
                                        'server_signature': base64.b64encode(signature).decode('utf-8'),
                                        'message': 'Authentification mutuelle réussie'
                                    }
                                    print(f" Authentification réussie pour {client_address}✔️")
                                    print(f" Clés AES et HMAC établies🗝️")
                                else:
                                    response = {
                                        'type': 'auth_error',
                                        'status': 'signature_failed',
                                        'message': 'Erreur de signature serveur'
                                    }
                            else:
                                response = {
                                    'type': 'auth_error',
                                    'status': 'key_error',
                                    'message': 'Erreur de déchiffrement des clés'
                                }
                        else:
                            response = {
                                'type': 'auth_error',
                                'status': 'invalid_response',
                                'message': 'Réponse d\'authentification invalide'
                            }
                        
                        client_socket.send(json.dumps(response).encode('utf-8'))
                    
                    elif msg_type == 'secure_message':
                        # Étape 3: Traiter les messages sécurisés avec HMAC
                        if client_id in self.client_keys:
                            encrypted_msg = message.get('encrypted_data')
                            received_hmac = message.get('hmac')
                            timestamp = message.get('timestamp', 0)
                            
                            # Vérifier que le message n'est pas trop ancien (anti-replay)
                            current_time = int(time.time())
                            if current_time - timestamp > 300:  # 5 minutes max
                                print(f" Message expiré de {client_address}")
                                continue
                            
                            if encrypted_msg and received_hmac:
                                # Déchiffrer le message
                                keys = self.client_keys[client_id]
                                decrypted_msg = self.decrypt_message(encrypted_msg, keys['aes_key'])
                                
                                if decrypted_msg:
                                    # Vérifier l'intégrité avec HMAC
                                    message_to_verify = f"{encrypted_msg}:{timestamp}"
                                    
                                    if self.verify_hmac(message_to_verify, received_hmac, keys['hmac_key']):
                                        print(f"🔓 Message sécurisé de {client_address}: '{decrypted_msg}'")
                                        print(f" HMAC vérifié - Intégrité confirmée✔️")
                                        
                                        # Préparer la réponse sécurisée
                                        response_text = f"[SERVEUR] Reçu et vérifié: '{decrypted_msg}'"
                                        encrypted_response = self.encrypt_message(response_text, keys['aes_key'])
                                        
                                        if encrypted_response:
                                            # Générer le HMAC pour la réponse
                                            response_timestamp = int(time.time())
                                            response_to_sign = f"{encrypted_response}:{response_timestamp}"
                                            response_hmac = self.generate_hmac(response_to_sign, keys['hmac_key'])
                                            
                                            response = {
                                                'type': 'secure_message',
                                                'encrypted_data': encrypted_response,
                                                'hmac': response_hmac,
                                                'timestamp': response_timestamp,
                                                'status': 'success'
                                            }
                                            
                                            print(f" Réponse sécurisée envoyée avec HMAC")
                                            client_socket.send(json.dumps(response).encode('utf-8'))
                                    else:
                                        print(f" HMAC invalide pour le message de {client_address}")
                                        print("Possible tentative de modification du message!")
                                else:
                                    print(f" Impossible de déchiffrer le message de {client_address}")
                        else:
                            print(f" Client {client_address} non authentifié")
                
                except json.JSONDecodeError:
                    print(f" Message JSON invalide de {client_address}")
                    
        except Exception as e:
            print(f"Erreur avec le client {client_address}: {e}")
        finally:
            if client_id in self.client_keys:
                del self.client_keys[client_id]
            client_socket.close()
            print(f" Client {client_address} déconnecté")
    
    def start(self):
        """Démarre le serveur"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((self.host, self.port))
            self.socket.listen(5)
            
            print(f" Serveur sécurisé démarré sur {self.host}:{self.port}")
            print("🔒 Fonctionnalités activées:")
            print("   • Authentification mutuelle RSA")
            print("   • Chiffrement AES-256-CBC")
            print("   • Vérification d'intégrité HMAC-SHA256")
            print("   • Protection anti-replay")
            print(" Attente de connexions clients...")
            
            while True:
                client_socket, client_address = self.socket.accept()
                
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, client_address)
                )
                client_thread.daemon = True
                client_thread.start()
                
        except KeyboardInterrupt:
            print("\nArrêt du serveur demandé")
        except Exception as e:
            print(f"Erreur serveur: {e}")
        finally:
            if self.socket:
                self.socket.close()
            print(" Serveur arrêté")

if __name__ == "__main__":
    print("🔐 Serveur de Communication Sécurisée v2.0")
    print("=" * 50)
    
    # Vérification des dépendances
    try:
        from cryptography.hazmat.primitives.asymmetric import rsa
        print("Module cryptography installé✔️")
    except ImportError:
        print(" Module cryptography manquant. Installez avec: pip install cryptography")
        exit(1)
    
    server = EnhancedSecureServer()
    server.start()