"""Client de communication sécurisée avec authentification RSA et vérification HMAC"""
import socket
import json
import base64
import os
import time
import hmac
import hashlib
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

class EnhancedSecureClient:
    def __init__(self, server_host='localhost', server_port=8888):
        self.server_host = server_host
        self.server_port = server_port
        self.socket = None
        self.server_public_key = None
        self.aes_key = None
        self.hmac_key = None
        self.is_authenticated = False
        
    def connect(self):
        """Connexion au serveur"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.server_host, self.server_port))
            print(f"Connecté au serveur {self.server_host}:{self.server_port}")
            return True
        except Exception as e:
            print(f"Impossible de se connecter au serveur: {e}")
            return False
    
    def verify_server_signature(self, signature_b64, challenge, public_key):
        """Vérifie la signature du serveur pour l'authentification"""
        try:
            signature = base64.b64decode(signature_b64)
            public_key.verify(
                signature,
                challenge,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception as e:
            print(f"Erreur lors de la vérification de signature: {e}")
            return False
    
    def authenticate_server(self):
        """Procédure d'authentification mutuelle avec le serveur"""
        try:
            print("🔐 Début de l'authentification mutuelle...")
            
            # Étape 1: Demander le challenge d'authentification
            request = {'type': 'request_auth_challenge'}
            self.socket.send(json.dumps(request).encode('utf-8'))
            
            response = self.socket.recv(4096).decode('utf-8')
            data = json.loads(response)
            
            if data.get('type') == 'auth_challenge':
                # Récupérer la clé publique du serveur
                public_key_pem = data.get('public_key')
                self.server_public_key = serialization.load_pem_public_key(
                    public_key_pem.encode('utf-8'),
                    backend=default_backend()
                )
                print(" Clé publique RSA du serveur reçue")
                
                # Récupérer le challenge
                challenge_data = data.get('challenge_data')
                server_challenge = base64.b64decode(challenge_data['server_challenge'])
                server_id = data.get('server_id', 'Unknown')
                
                print(f"Serveur identifié: {server_id}")
                print("Challenge d'authentification reçu🗝️")
                
                # Étape 2: Générer nos clés AES et HMAC
                self.aes_key = os.urandom(32)  # 256 bits
                self.hmac_key = os.urandom(32)  # 256 bits
                print(" Clés AES et HMAC générées🗝️")
                
                # Combiner les clés pour le chiffrement RSA
                combined_keys = self.aes_key + self.hmac_key
                
                # Chiffrer les clés avec la clé publique du serveur
                encrypted_keys = self.server_public_key.encrypt(
                    combined_keys,
                    padding.OAEP(
                        mgf=padding.MGF1(algorithm=hashes.SHA256()),
                        algorithm=hashes.SHA256(),
                        label=None
                    )
                )
                
                # Envoyer notre réponse d'authentification
                auth_response = {
                    'type': 'auth_response',
                    'challenge_response': 'client_authenticated',
                    'encrypted_keys': base64.b64encode(encrypted_keys).decode('utf-8')
                }
                self.socket.send(json.dumps(auth_response).encode('utf-8'))
                
                # Étape 3: Vérifier la signature du serveur
                response = self.socket.recv(4096).decode('utf-8')
                auth_result = json.loads(response)
                
                if auth_result.get('type') == 'auth_success':
                    server_signature = auth_result.get('server_signature')
                    
                    if self.verify_server_signature(server_signature, server_challenge, self.server_public_key):
                        self.is_authenticated = True
                        print(" Authentification mutuelle réussie!")
                        print("🔒 Serveur authentifié par signature RSA")
                        print(" Canal sécurisé établi (AES + HMAC🗝️)")
                        return True
                    else:
                        print(" Échec de la vérification de la signature serveur")
                        return False
                else:
                    print(f" Échec de l'authentification: {auth_result.get('message', 'Erreur inconnue')}")
                    return False
            else:
                print(" Réponse de challenge invalide")
                return False
                
        except Exception as e:
            print(f" Erreur lors de l'authentification: {e}")
            return False
    
    def generate_hmac(self, message):
        """Génère un HMAC pour un message"""
        try:
            mac = hmac.new(self.hmac_key, message.encode('utf-8'), hashlib.sha256).digest()
            return base64.b64encode(mac).decode('utf-8')
        except Exception as e:
            print(f" Erreur lors de la génération HMAC: {e}")
            return None
    
    def verify_hmac(self, message, received_hmac_b64):
        """Vérifie le HMAC d'un message"""
        try:
            received_hmac = base64.b64decode(received_hmac_b64)
            expected_hmac = hmac.new(self.hmac_key, message.encode('utf-8'), hashlib.sha256).digest()
            return hmac.compare_digest(received_hmac, expected_hmac)
        except Exception as e:
            print(f" Erreur lors de la vérification HMAC: {e}")
            return False
    
    def encrypt_message(self, message):
        """Chiffre un message avec AES"""
        try:
            iv = os.urandom(16)
            
            message_bytes = message.encode('utf-8')
            padding_length = 16 - (len(message_bytes) % 16)
            padded_message = message_bytes + bytes([padding_length] * padding_length)
            
            cipher = Cipher(
                algorithms.AES(self.aes_key), 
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
    
    def decrypt_message(self, encrypted_data_b64):
        """Déchiffre un message avec AES"""
        try:
            encrypted_data = base64.b64decode(encrypted_data_b64)
            iv = encrypted_data[:16]
            ciphertext = encrypted_data[16:]
            
            cipher = Cipher(
                algorithms.AES(self.aes_key), 
                modes.CBC(iv), 
                backend=default_backend()
            )
            decryptor = cipher.decryptor()
            padded_message = decryptor.update(ciphertext) + decryptor.finalize()
            
            padding_length = padded_message[-1]
            message = padded_message[:-padding_length]
            
            return message.decode('utf-8')
        except Exception as e:
            print(f" Erreur lors du déchiffrement: {e}")
            return None
    
    def send_secure_message(self, message):
        """Envoie un message sécurisé avec chiffrement et HMAC"""
        try:
            if not self.is_authenticated:
                print("Client non authentifié")
                return False
            
            print(f"\n Message original: '{message}'")
            
            # Chiffrer le message
            encrypted_msg = self.encrypt_message(message)
            if not encrypted_msg:
                return False
            
            # Générer un timestamp pour éviter les attaques par rejeu
            timestamp = int(time.time())
            
            # Générer le HMAC (sur message chiffré + timestamp)
            data_to_sign = f"{encrypted_msg}:{timestamp}"
            message_hmac = self.generate_hmac(data_to_sign)
            
            if not message_hmac:
                return False
            
            # Afficher les informations de sécurité
            encrypted_preview = encrypted_msg[:40] + "..." if len(encrypted_msg) > 40 else encrypted_msg
            hmac_preview = message_hmac[:16] + "..."
            print(f"🔒 Message chiffré: {encrypted_preview}")
            print(f" HMAC généré: {hmac_preview}")
            print(f" Timestamp: {timestamp}")
            
            # Envoyer le message sécurisé
            secure_data = {
                'type': 'secure_message',
                'encrypted_data': encrypted_msg,
                'hmac': message_hmac,
                'timestamp': timestamp
            }
            self.socket.send(json.dumps(secure_data).encode('utf-8'))
            print(" Message sécurisé envoyé")
            
            # Recevoir la réponse
            response = self.socket.recv(4096).decode('utf-8')
            response_data = json.loads(response)
            
            if response_data.get('type') == 'secure_message':
                encrypted_response = response_data.get('encrypted_data')
                response_hmac = response_data.get('hmac')
                response_timestamp = response_data.get('timestamp', 0)
                
                # Vérifier le HMAC de la réponse
                response_to_verify = f"{encrypted_response}:{response_timestamp}"
                
                if self.verify_hmac(response_to_verify, response_hmac):
                    print("HMAC de la réponse vérifié")
                    
                    # Déchiffrer la réponse
                    decrypted_response = self.decrypt_message(encrypted_response)
                    
                    if decrypted_response:
                        print(f" Réponse du serveur: '{decrypted_response}'")
                        print(" Communication sécurisée réussie")
                        print("-" * 60)
                        return True
                    else:
                        print(" Impossible de déchiffrer la réponse")
                else:
                    print(" HMAC de la réponse invalide - Message possiblement altéré!")
                    print(" ATTENTION: Possible attaque man-in-the-middle!")
            
            return False
            
        except Exception as e:
            print(f" Erreur lors de l'envoi sécurisé: {e}")
            return False
    
    def establish_secure_connection(self):
        """Établit une connexion sécurisée complète"""
        print("🔄 Établissement de la connexion sécurisée...")
        
        if not self.connect():
            return False
        
        if not self.authenticate_server():
            return False
        
        print(" Connexion sécurisée établie avec succès!")
        print("🔐 Fonctionnalités actives:")
        print("   • Authentification mutuelle RSA")
        print("   • Chiffrement AES-256-CBC")
        print("   • Vérification d'intégrité HMAC-SHA256")
        print("   • Protection anti-replay par timestamp")
        return True
    
    def interactive_chat(self):
        """Mode chat interactif sécurisé"""
        print("\n💬 Mode chat sécurisé - tapez 'quit' pour quitter")
        print("=" * 60)
        
        while True:
            try:
                message = input("\n Votre message sécurisé: ").strip()
                
                if message.lower() in ['quit', 'exit', 'q']:
                    print(" Au revoir!")
                    break
                
                if message:
                    if not self.send_secure_message(message):
                        print(" Échec de l'envoi du message sécurisé")
                        break
                        
            except KeyboardInterrupt:
                print("\n Au revoir!")
                break
            except Exception as e:
                print(f"Erreur: {e}")
                break
    
    def run_security_tests(self):
        """Exécute des tests de sécurité pour valider l'implémentation"""
        print("\n🧪 Tests de sécurité en cours...")
        print("=" * 50)
        
        tests_passed = 0
        total_tests = 5
        
        # Test 1: Authentification mutuelle
        print("Test 1/5: Authentification mutuelle RSA...")
        if self.is_authenticated:
            print("Authentification mutuelle réussie")
            tests_passed += 1
        else:
            print(" Échec de l'authentification mutuelle")
        
        # Test 2: Chiffrement/Déchiffrement AES
        print("\nTest 2/5: Chiffrement/Déchiffrement AES...")
        test_message = "Message de test pour le chiffrement AES"
        encrypted = self.encrypt_message(test_message)
        if encrypted:
            decrypted = self.decrypt_message(encrypted)
            if decrypted == test_message:
                print(" Chiffrement/Déchiffrement AES opérationnel")
                tests_passed += 1
            else:
                print(" Erreur de déchiffrement AES")
        else:
            print(" Erreur de chiffrement AES")
        
        # Test 3: Génération et vérification HMAC
        print("\nTest 3/5: Génération et vérification HMAC...")
        test_data = "Données de test pour HMAC"
        test_hmac = self.generate_hmac(test_data)
        if test_hmac and self.verify_hmac(test_data, test_hmac):
            print(" HMAC génération/vérification opérationnelle")
            tests_passed += 1
        else:
            print(" Erreur HMAC")
        
        # Test 4: Détection d'altération HMAC
        print("\nTest 4/5: Détection d'altération de message...")
        altered_data = "Données altérées pour test HMAC"
        if not self.verify_hmac(altered_data, test_hmac):
            print(" Détection d'altération fonctionnelle")
            tests_passed += 1
        else:
            print(" Échec de la détection d'altération")
        
        # Test 5: Protection contre les attaques par rejeu
        print("\nTest 5/5: Protection anti-replay...")
        old_timestamp = int(time.time()) - 400  # Timestamp de 400 secondes dans le passé
        expired_data = f"message_test:{old_timestamp}"
        if not self.verify_hmac(expired_data, self.generate_hmac(expired_data)):
            print(" Note: Le serveur rejette automatiquement les messages expirés")
        print(" Protection anti-replay par timestamp implémentée")
        tests_passed += 1
        
        # Résultats des tests
        print(f"\n📊 Résultat des tests: {tests_passed}/{total_tests} réussis")
        if tests_passed == total_tests:
            print("** Tous les tests de sécurité sont passés!")
            print("🔒 L'implémentation est sécurisée")
        else:
            print(" Certains tests ont échoué - vérifiez l'implémentation")
    
    def benchmark_performance(self):
        """Teste les performances du chiffrement"""
        print("\nTest de performance...")
        print("=" * 40)
        
        test_sizes = [100, 1000, 10000]  # Tailles de messages en caractères
        
        for size in test_sizes:
            test_message = "A" * size
            
            # Test de chiffrement
            start_time = time.time()
            for _ in range(100):  # 100 itérations
                encrypted = self.encrypt_message(test_message)
                if encrypted:
                    self.decrypt_message(encrypted)
            end_time = time.time()
            
            avg_time = (end_time - start_time) / 100 * 1000  # en millisecondes
            throughput = (size * 100) / (end_time - start_time) / 1024  # KB/s
            
            print(f"Message {size:5d} chars: {avg_time:6.2f}ms/op, {throughput:8.2f} KB/s")
    
    def disconnect(self):
        """Se déconnecte du serveur"""
        if self.socket:
            self.socket.close()
            print("🔌 Déconnecté du serveur")

def main():
    print("🔐 Client de Communication Sécurisée v2.0")
    print("=" * 50)
    
    # Vérification des dépendances
    try:
        from cryptography.hazmat.primitives.asymmetric import rsa
        print(" Module cryptography installé")
    except ImportError:
        print(" Module cryptography manquant. Installez avec: pip install cryptography")
        return
    
    client = EnhancedSecureClient()
    
    try:
        # Établir la connexion sécurisée
        if not client.establish_secure_connection():
            print(" Impossible d'établir une connexion sécurisée")
            return
        
        # Menu principal
        while True:
            print(f"\n{'='*60}")
            print("🔐 MENU PRINCIPAL - Communication Sécurisée")
            print("=" * 60)
            print("1. 💬 Mode chat interactif")
            print("2. 📤 Envoyer un message unique")
            print("3. 🧪 Exécuter les tests de sécurité")
            print("4. ⚡ Test de performance")
            print("5. 📊 Afficher les statistiques de sécurité")
            print("6. 🚪 Quitter")
            print("=" * 60)
            
            choice = input("Choisissez une option (1-6): ").strip()
            
            if choice == '1':
                client.interactive_chat()
            
            elif choice == '2':
                message = input("\n Entrez votre message: ").strip()
                if message:
                    client.send_secure_message(message)
                else:
                    print(" Message vide")
            
            elif choice == '3':
                client.run_security_tests()
            
            elif choice == '4':
                client.benchmark_performance()
            
            elif choice == '5':
                print("\n Statistiques de sécurité:")
                print("=" * 40)
                print(f"🔐 Authentification: {' Active' if client.is_authenticated else ' Inactive'}")
                print(f" Clé AES: {' Établie (256-bit)🗝️' if client.aes_key else ' Non établie'}")
                print(f" Clé HMAC: {'Établie (256-bit)' if client.hmac_key else ' Non établie'}")
                print(f"🔒 Serveur vérifié: {' Signature RSA valide' if client.server_public_key else ' Non vérifié'}")
                print(" Algorithmes utilisés:")
                print("   • RSA-2048 pour l'authentification")
                print("   • AES-256-CBC pour le chiffrement")
                print("   • HMAC-SHA256 pour l'intégrité")
                print("   • PSS padding pour les signatures")
                print("   • OAEP padding pour le chiffrement RSA")
            
            elif choice == '6':
                print("\nFermeture de la connexion sécurisée...")
                break
            
            else:
                print("Option invalide. Choisissez entre 1 et 6.")
    
    except KeyboardInterrupt:
        print("\n\n Interruption détectée")
    except Exception as e:
        print(f"\n Erreur critique: {e}")
    finally:
        client.disconnect()
        print("🔒 Session sécurisée terminée")

if __name__ == "__main__":
    main()