# Importation du module hashlib pour les fonctions de hachage
import hashlib
# Importation du module re pour les expressions régulières
import re
# Importation des types List et Optional pour les annotations de type
from typing import List, Optional

# Définition de la classe principale pour analyser et cracker les hash
class HashAnalyzer:
    """Analyse et craque les hash courants"""
    
    # Dictionnaire qui associe la longueur d'un hash à ses types possibles
    HASH_TYPES = {
        32: ["MD5", "NTLM"],          # Hash de 32 caractères
        40: ["SHA-1"],                 # Hash de 40 caractères
        56: ["SHA-224"],               # Hash de 56 caractères
        64: ["SHA-256"],               # Hash de 64 caractères
        96: ["SHA-384"],               # Hash de 96 caractères
        128: ["SHA-512"]               # Hash de 128 caractères
    }
    
    # Méthode d'initialisation de la classe
    def __init__(self):
        # Charge une liste de mots de passe communs pour le cracking
        self.common_passwords = self._load_common_passwords()
    
    # Méthode privée qui retourne une liste de mots de passe fréquents
    def _load_common_passwords(self) -> List[str]:
        """Charge une liste de mots de passe courants"""
        # Retourne une liste des 30 mots de passe les plus utilisés
        return [
            "password", "123456", "12345678", "qwerty", "abc123",
            "monkey", "1234567", "letmein", "trustno1", "dragon",
            "baseball", "111111", "iloveyou", "master", "sunshine",
            "ashley", "bailey", "passw0rd", "shadow", "123123",
            "654321", "superman", "qazwsx", "michael", "football",
            "admin", "root", "test", "user", "welcome"
        ]
    
    # Méthode qui identifie le type de hash en fonction de sa longueur
    def identify_hash(self, hash_string: str) -> List[str]:
        """Identifie le type de hash basé sur sa longueur"""
        # Supprime les espaces au début et à la fin du hash
        hash_string = hash_string.strip()
        
        # Vérifie si la chaîne contient uniquement des caractères hexadécimaux (0-9, a-f, A-F)
        if not re.match(r'^[a-fA-F0-9]+$', hash_string):
            # Retourne un message d'erreur si le format n'est pas valide
            return ["Format invalide - pas un hash hexadécimal"]
        
        # Calcule la longueur du hash
        length = len(hash_string)
        # Retourne le type de hash correspondant ou "inconnu" si non trouvé
        return self.HASH_TYPES.get(length, ["Type de hash inconnu"])
    
    # Méthode qui hash un mot de passe avec l'algorithme spécifié
    def hash_password(self, password: str, algorithm: str) -> str:
        """Hash un mot de passe avec l'algorithme spécifié"""
        # Dictionnaire qui associe le nom de l'algorithme à sa fonction hashlib
        algorithms = {
            "MD5": hashlib.md5,           # Algorithme MD5
            "SHA-1": hashlib.sha1,        # Algorithme SHA-1
            "SHA-224": hashlib.sha224,    # Algorithme SHA-224
            "SHA-256": hashlib.sha256,    # Algorithme SHA-256
            "SHA-384": hashlib.sha384,    # Algorithme SHA-384
            "SHA-512": hashlib.sha512     # Algorithme SHA-512
        }
        
        # Vérifie si l'algorithme demandé est supporté
        if algorithm not in algorithms:
            # Lève une erreur si l'algorithme n'est pas reconnu
            raise ValueError(f"Algorithme non supporté: {algorithm}")
        
        # Encode le mot de passe en bytes, le hash, et retourne le résultat en hexadécimal
        return algorithms[algorithm](password.encode()).hexdigest()
    
    def crack_hash(self, target_hash: str, wordlist: Optional[List[str]] = None) -> Optional[str]:
        """Tente de cracker un hash avec une liste de mots"""
        target_hash = target_hash.strip().lower()
        
        # Identifier le type de hash
        hash_types = self.identify_hash(target_hash)
        
        if "invalide" in hash_types[0] or "inconnu" in hash_types[0]:
            print(f"[!] {hash_types[0]}")
            return None
        
        print(f"[*] Type(s) de hash détecté(s): {', '.join(hash_types)}")
        
        # Utiliser la liste par défaut si aucune n'est fournie
        if wordlist is None:
            wordlist = self.common_passwords
        
        print(f"[*] Tentative de crack avec {len(wordlist)} mots de passe...")
        
        # Essayer chaque type de hash possible
        for hash_type in hash_types:
            if hash_type in ["NTLM"]:  # NTLM nécessite une lib spéciale
                continue
                
            print(f"\n[*] Test avec {hash_type}...")
            
            for i, password in enumerate(wordlist, 1):
                try:
                    hashed = self.hash_password(password, hash_type)
                    
                    if hashed.lower() == target_hash:
                        print(f"\n[+] TROUVÉ! Mot de passe: '{password}'")
                        print(f"[+] Algorithme: {hash_type}")
                        print(f"[+] Trouvé après {i} tentatives")
                        return password
                except:
                    continue
        
        print("\n[-] Mot de passe non trouvé dans la liste")
        return None
    
    def generate_rainbow_table(self, wordlist: List[str], algorithm: str = "MD5") -> dict:
        """Génère une rainbow table pour un algorithme donné"""
        print(f"[*] Génération de la rainbow table ({algorithm})...")
        rainbow_table = {}
        
        for password in wordlist:
            hashed = self.hash_password(password, algorithm)
            rainbow_table[hashed] = password
        
        print(f"[+] {len(rainbow_table)} hash générés")
        return rainbow_table

# Exemple d'utilisation
if __name__ == "__main__":
    analyzer = HashAnalyzer()
    
    # Test 1: Identifier un type de hash
    print("=== TEST 1: Identification de hash ===")
    test_hash = "5f4dcc3b5aa765d61d8327deb882cf99"  # MD5 de "password"
    hash_types = analyzer.identify_hash(test_hash)
    print(f"Hash: {test_hash}")
    print(f"Type(s): {', '.join(hash_types)}\n")
    
    # Test 2: Cracker un hash MD5
    print("=== TEST 2: Cracking de hash ===")
    result = analyzer.crack_hash(test_hash)
    
    # Test 3: Générer des hash
    print("\n=== TEST 3: Génération de hash ===")
    password = "monmotdepasse"
    for algo in ["MD5", "SHA-1", "SHA-256"]:
        hashed = analyzer.hash_password(password, algo)
        print(f"{algo}: {hashed}")
    
    # Test 4: Rainbow table
    print("\n=== TEST 4: Rainbow Table ===")
    custom_wordlist = ["admin", "root", "password", "test"]
    rainbow = analyzer.generate_rainbow_table(custom_wordlist, "SHA-256")
    print("\nExemples de la table:")
    for i, (hash_val, pwd) in enumerate(list(rainbow.items())[:3]):
        print(f"  {pwd} -> {hash_val}")