

import struct
import binascii
from typing import List, Tuple, Union, Optional

class MD5:
    """
    Implémentation de l'algorithme MD5 décrit dans le cours.
    MD5 produit une empreinte numérique (condensat) de 128 bits (16 octets).
    """
    
    def __init__(self):
        """
        Initialisation des constantes utilisées par l'algorithme MD5,
        telles que définies dans le cours (page 22).
        """
        # Constantes d'initialisation pour les registres A, B, C, D (représentant l'état du hash)
        self.A = 0x67452301  # En little-endian: 01 23 45 67
        self.B = 0xEFCDAB89  # En little-endian: 89 AB CD EF  
        self.C = 0x98BADCFE  # En little-endian: FE DC BA 98
        self.D = 0x10325476  # En little-endian: 76 54 32 10
        
        # Table des constantes Ti = floor(2^32 * abs(sin(i))) pour i de 1 à 64
        # Ces valeurs sont utilisées dans les quatre rondes de l'algorithme (pages 23-26)
        self.T = [
            # Ronde 1 (indices 0-15)
            0xd76aa478, 0xe8c7b756, 0x242070db, 0xc1bdceee,
            0xf57c0faf, 0x4787c62a, 0xa8304613, 0xfd469501,
            0x698098d8, 0x8b44f7af, 0xffff5bb1, 0x895cd7be,
            0x6b901122, 0xfd987193, 0xa679438e, 0x49b40821,
            
            # Ronde 2 (indices 16-31)
            0xf61e2562, 0xc040b340, 0x265e5a51, 0xe9b6c7aa,
            0xd62f105d, 0x02441453, 0xd8a1e681, 0xe7d3fbc8,
            0x21e1cde6, 0xc33707d6, 0xf4d50d87, 0x455a14ed,
            0xa9e3e905, 0xfcefa3f8, 0x676f02d9, 0x8d2a4c8a,
            
            # Ronde 3 (indices 32-47)
            0xfffa3942, 0x8771f681, 0x6d9d6122, 0xfde5380c,
            0xa4beea44, 0x4bdecfa9, 0xf6bb4b60, 0xbebfbc70,
            0x289b7ec6, 0xeaa127fa, 0xd4ef3085, 0x04881d05,
            0xd9d4d039, 0xe6db99e5, 0x1fa27cf8, 0xc4ac5665,
            
            # Ronde 4 (indices 48-63)
            0xf4292244, 0x432aff97, 0xab9423a7, 0xfc93a039,
            0x655b59c3, 0x8f0ccc92, 0xffeff47d, 0x85845dd1,
            0x6fa87e4f, 0xfe2ce6e0, 0xa3014314, 0x4e0811a1,
            0xf7537e82, 0xbd3af235, 0x2ad7d2bb, 0xeb86d391
        ]
        
        # Décalages pour chaque opération dans les 4 rondes (64 opérations au total)
        # Ces valeurs sont utilisées pour les rotations à gauche dans l'algorithme (pages 23-26)
        self.shifts = [
            # Ronde 1: [ABCD  0  7] [DABC  1 12] [CDAB  2 17] [BCDA  3 22] ...
            7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22,
            
            # Ronde 2: [ABCD  1  5] [DABC  6  9] [CDAB 11 14] [BCDA  0 20] ...
            5,  9, 14, 20, 5,  9, 14, 20, 5,  9, 14, 20, 5,  9, 14, 20,
            
            # Ronde 3: [ABCD  5  4] [DABC  8 11] [CDAB 11 16] [BCDA 14 23] ...
            4, 11, 16, 23, 4, 11, 16, 23, 4, 11, 16, 23, 4, 11, 16, 23,
            
            # Ronde 4: [ABCD  0  6] [DABC  7 10] [CDAB 14 15] [BCDA  5 21] ...
            6, 10, 15, 21, 6, 10, 15, 21, 6, 10, 15, 21, 6, 10, 15, 21
        ]
    
    def _left_rotate(self, x: int, c: int) -> int:
        """
        Effectue une rotation à gauche de c bits sur une valeur de 32 bits.
        
        Args:
            x: Valeur à faire tourner (32 bits)
            c: Nombre de bits pour la rotation à gauche
            
        Returns:
            Résultat de la rotation
        """
        # Rotation à gauche: (x << c) OR (x >> (32-c))
        # Le masque 0xFFFFFFFF garantit que le résultat reste sur 32 bits
        return ((x << c) | (x >> (32 - c))) & 0xFFFFFFFF
    
    def _prepare_message(self, message: bytes) -> List[int]:
        """
        Prépare le message pour le traitement par l'algorithme MD5 selon les étapes suivantes:
        1. Ajout d'un bit '1' à la fin du message
        2. Ajout de bits '0' jusqu'à ce que la longueur soit congrue à 448 modulo 512
        3. Ajout de la longueur originale du message sur 64 bits
        
        Args:
            message: Message à préparer (en bytes)
            
        Returns:
            Liste de blocs de 32 bits prêts pour le traitement
        """
        # Calculer la longueur originale du message en bits
        msg_len_bits = (8 * len(message)) & 0xFFFFFFFFFFFFFFFF
        
        # Étape 1: Ajouter le bit '1' suivi de bits '0'
        message = bytearray(message)
        message.append(0x80)  # 0x80 = 10000000 en binaire (bit '1' suivi de 7 bits '0')
        
        # Étape 2: Ajouter des octets nuls (0x00) jusqu'à ce que la longueur soit congrue à 56 modulo 64
        # (448 bits = 56 octets, 512 bits = 64 octets)
        while (len(message) % 64) != 56:
            message.append(0)
        
        # Étape 3: Ajouter la longueur originale du message sur 64 bits
        # Le format '<Q' signifie: little-endian, entier non signé de 64 bits
        message += struct.pack('<Q', msg_len_bits)
        
        # Convertir le message en blocs de 32 bits (4 octets) pour le traitement
        # Le format '<I' signifie: little-endian, entier non signé de 32 bits
        blocks = []
        for i in range(0, len(message), 4):
            blocks.append(struct.unpack('<I', message[i:i+4])[0])
        
        return blocks
    
    def _process_blocks(self, blocks: List[int]) -> Tuple[int, int, int, int]:
        """
        Traite les blocs de message selon l'algorithme MD5.
        
        Args:
            blocks: Liste de blocs de 32 bits à traiter
            
        Returns:
            Tuple contenant les quatre registres A, B, C, D après traitement
        """
        # Initialiser les registres A, B, C, D avec les valeurs constantes
        a, b, c, d = self.A, self.B, self.C, self.D
        
        # Traiter chaque bloc de 512 bits (16 mots de 32 bits)
        for i in range(0, len(blocks), 16):
            # Sauvegarder les valeurs actuelles des registres
            aa, bb, cc, dd = a, b, c, d
            
            # Effectuer 64 opérations réparties en 4 rondes de 16 opérations chacune
            for j in range(64):
                if j < 16:
                    # Ronde 1: F(X,Y,Z) = (X AND Y) OR (NOT X AND Z)
                    f = (b & c) | ((~b) & d)
                    g = j  # Dans la ronde 1, on prend les blocs dans l'ordre
                elif j < 32:
                    # Ronde 2: F(X,Y,Z) = (X AND Z) OR (Y AND NOT Z)
                    f = (d & b) | (c & (~d))
                    g = (5 * j + 1) % 16  # Sélection non séquentielle des blocs
                elif j < 48:
                    # Ronde 3: F(X,Y,Z) = X XOR Y XOR Z
                    f = b ^ c ^ d
                    g = (3 * j + 5) % 16  # Sélection non séquentielle des blocs
                else:
                    # Ronde 4: F(X,Y,Z) = Y XOR (X OR NOT Z)
                    f = c ^ (b | (~d))
                    g = (7 * j) % 16  # Sélection non séquentielle des blocs
                
                # Mise à jour des registres avec l'opération de base de MD5
                temp = d
                d = c
                c = b
                # La formule principale de mise à jour: b = b + ((a + f + T[j] + blocks[g]) << s)
                # où s est le décalage spécifique à cette opération
                b = (b + self._left_rotate((a + f + self.T[j] + blocks[i + g]) & 0xFFFFFFFF, 
                                         self.shifts[j])) & 0xFFFFFFFF
                a = temp
            
            # Ajouter le résultat du bloc actuel aux registres
            a = (a + aa) & 0xFFFFFFFF
            b = (b + bb) & 0xFFFFFFFF
            c = (c + cc) & 0xFFFFFFFF
            d = (d + dd) & 0xFFFFFFFF
        
        return a, b, c, d
    
    def hash(self, message: Union[str, bytes]) -> str:
        """
        Calcule le hachage MD5 d'un message.
        
        Args:
            message: Message à hacher (chaîne ou bytes)
            
        Returns:
            Empreinte MD5 en hexadécimal (32 caractères)
        """
        # Convertir le message en bytes si nécessaire
        if isinstance(message, str):
            message = message.encode('utf-8')
        
        # Préparer le message en suivant la spécification MD5
        blocks = self._prepare_message(message)
        
        # Traiter les blocs selon l'algorithme MD5
        a, b, c, d = self._process_blocks(blocks)
        
        # Concaténer les registres A, B, C, D pour former le condensat final
        # MD5 utilise le format little-endian pour les registres
        digest = struct.pack('<IIII', a, b, c, d)
        
        # Convertir en représentation hexadécimale (32 caractères)
        return binascii.hexlify(digest).decode('ascii')


def demonstrate_md5_properties(md5_hasher: MD5) -> None:
    """
    Démontre les propriétés principales de la fonction de hachage MD5.
    
    Args:
        md5_hasher: Instance de la classe MD5
    """
    print("\n====== DÉMONSTRATION DES PROPRIÉTÉS DE MD5 ======")
    
    # 1. Taille fixe de l'empreinte
    print("\n1. TAILLE FIXE DE L'EMPREINTE (128 BITS)")
    messages = [
        "a",
        "abc",
        "Le hachage produit toujours une empreinte de taille fixe, quelle que soit la taille du message original.",
        "a" * 1000  # Une chaîne de 1000 'a'
    ]
    
    for i, msg in enumerate(messages):
        digest = md5_hasher.hash(msg)
        print(f"Message {i+1} ({len(msg)} caractères): {digest} ({len(digest)*4} bits)")
    
    # 2. Effet avalanche (sensibilité aux modifications)
    print("\n2. EFFET AVALANCHE (SENSIBILITÉ AUX MODIFICATIONS)")
    original = "Ceci est un message de test."
    modified = "Ceci est un message de texte."  # Un seul caractère changé: 's' -> 'x'
    
    hash1 = md5_hasher.hash(original)
    hash2 = md5_hasher.hash(modified)
    
    print(f"Message original: {original}")
    print(f"MD5: {hash1}")
    print(f"Message modifié: {modified}")
    print(f"MD5: {hash2}")
    
    # Calculer le nombre de bits différents
    bin1 = bin(int(hash1, 16))[2:].zfill(128)
    bin2 = bin(int(hash2, 16))[2:].zfill(128)
    diff_count = sum(1 for a, b in zip(bin1, bin2) if a != b)
    diff_percentage = (diff_count / 128) * 100
    
    print(f"Nombre de bits différents: {diff_count}/128 ({diff_percentage:.2f}%)")
    print("Cela démontre l'effet avalanche: un changement minime provoque un changement majeur du hachage.")
    


def demonstrate_md5_applications(md5_hasher: MD5) -> None:
    """
    Démontre les applications pratiques de MD5.
    
    Args:
        md5_hasher: Instance de la classe MD5
    """
    print("\n====== APPLICATIONS PRATIQUES DE MD5 ======")
    
    # 1. Vérification d'intégrité
    print("\n1. VÉRIFICATION D'INTÉGRITÉ")
    
    # Simuler un scénario de vérification d'intégrité
    original_file = "Document important.pdf"
    original_content = "Contenu du document qui ne doit pas être modifié."
    
    # Calculer le hachage original
    original_hash = md5_hasher.hash(original_content)
    print(f"Hachage original du fichier '{original_file}': {original_hash}")
    
    # Simuler une transmission intacte
    received_content1 = original_content
    received_hash1 = md5_hasher.hash(received_content1)
    
    print("\nScénario 1: Le fichier n'a pas été modifié")
    print(f"Hachage reçu: {received_hash1}")
    if received_hash1 == original_hash:
        print("✓ Vérification d'intégrité réussie: Le fichier est intact.")
    else:
        print("✗ Échec de la vérification: Le fichier a été modifié!")
    
    # Simuler une modification
    received_content2 = original_content + " Modification non autorisée."
    received_hash2 = md5_hasher.hash(received_content2)
    
    print("\nScénario 2: Le fichier a été modifié")
    print(f"Hachage reçu: {received_hash2}")
    if received_hash2 == original_hash:
        print("✓ Vérification d'intégrité réussie: Le fichier est intact.")
    else:
        print("✗ Échec de la vérification: Le fichier a été modifié!")
    
    # 2. Stockage sécurisé de mots de passe
    print("\n2. STOCKAGE SÉCURISÉ DE MOTS DE PASSE (comme mentionné page 19)")
    
    # Base de données simulée de mots de passe
    users = {
        "Ali": "01nov07",
        "Amine": "enima",
        "Salim": "asics01"
    }
    
    # Hacher les mots de passe pour le stockage
    password_db = {}
    print("Base de données de mots de passe hachés:")
    for username, password in users.items():
        hashed_password = md5_hasher.hash(password)
        password_db[username] = hashed_password
        print(f"{username}: {hashed_password}")
    
    # Simuler une authentification réussie
    print("\nTentative d'authentification pour Ali avec le mot de passe correct:")
    username = "Ali"
    password = "01nov07"
    
    input_hash = md5_hasher.hash(password)
    if username in password_db and password_db[username] == input_hash:
        print(f"✓ Authentification réussie pour {username}")
    else:
        print(f"✗ Échec d'authentification pour {username}")
    
    # Simuler une authentification échouée
    print("\nTentative d'authentification pour Ali avec un mot de passe incorrect:")
    username = "Ali"
    password = "motdepasse_incorrect"
    
    input_hash = md5_hasher.hash(password)
    if username in password_db and password_db[username] == input_hash:
        print(f"✓ Authentification réussie pour {username}")
    else:
        print(f"✗ Échec d'authentification pour {username}")


def main():
    """
    Fonction principale démontrant l'implémentation et les propriétés de MD5.
    """
    print("======= IMPLÉMENTATION ET DÉMONSTRATION DE MD5 =======")
    print("Basé sur le cours de cryptographie (pages 7-26)")
    
    # Créer une instance de notre implémentation MD5
    md5_hasher = MD5()
    
    # Tester avec quelques messages simples
    print("\n--- TESTS DE BASE ---")
    test_vectors = [
        ("", "d41d8cd98f00b204e9800998ecf8427e"),
        ("a", "0cc175b9c0f1b6a831c399e269772661"),
        ("abc", "900150983cd24fb0d6963f7d28e17f72"),
        ("message digest", "f96b697d7cb7938d525a2f31aaf161d0"),
        ("abcdefghijklmnopqrstuvwxyz", "c3fcd3d76192e4007dfb496cca67e13b")
    ]
    
    for message, expected in test_vectors:
        result = md5_hasher.hash(message)
        if result == expected:
            print(f"✓ Test réussi pour '{message}': {result}")
        else:
            print(f"✗ Test échoué pour '{message}': Obtenu {result}, Attendu {expected}")
    
    # Démontrer les propriétés de MD5
    demonstrate_md5_properties(md5_hasher)
    
    # Démontrer les applications de MD5
    demonstrate_md5_applications(md5_hasher)
    
    print("\n======= FIN DE LA DÉMONSTRATION =======")


if __name__ == "__main__":
    main()

