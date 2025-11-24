# Importation du module socket pour les connexions réseau
import socket
# Importation du module threading pour exécuter plusieurs tâches simultanément
import threading
# Importation de Queue pour gérer une file d'attente thread-safe
from queue import Queue
# Importation de datetime pour afficher les horodatages
from datetime import datetime

# Définition de la classe principale du scanner de ports
class PortScanner:
    # Méthode d'initialisation qui configure le scanner
    def __init__(self, target, ports=range(1, 1025), threads=100):
        # Stocke l'adresse IP ou le nom de domaine cible
        self.target = target
        # Définit la plage de ports à scanner (par défaut 1-1024)
        self.ports = ports
        # Nombre de threads pour scanner en parallèle (par défaut 100)
        self.threads = threads
        # Liste qui contiendra tous les ports ouverts trouvés
        self.open_ports = []
        # File d'attente thread-safe pour distribuer les ports aux threads
        self.queue = Queue()
        # Verrou pour protéger l'accès concurrent à la liste open_ports
        self.lock = threading.Lock()
        
    # Méthode qui tente de se connecter à un port spécifique
    def scan_port(self, port):
        """Tente de se connecter à un port spécifique"""
        try:
            # Crée un nouveau socket TCP/IP
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            # Définit un timeout de 1 seconde pour éviter de bloquer trop longtemps
            sock.settimeout(1)
            # Tente de se connecter au port (retourne 0 si succès)
            result = sock.connect_ex((self.target, port))
            
            # Si la connexion a réussi (result == 0), le port est ouvert
            if result == 0:
                # Acquiert le verrou pour modifier la liste de manière thread-safe
                with self.lock:
                    # Ajoute le port à la liste des ports ouverts
                    self.open_ports.append(port)
                    try:
                        # Tente de récupérer le nom du service associé au port
                        service = socket.getservbyport(port)
                    except:
                        # Si le service est inconnu, affiche "inconnu"
                        service = "inconnu"
                    # Affiche le port ouvert et son service
                    print(f"[+] Port {port} ouvert - Service: {service}")
            
            # Ferme le socket pour libérer les ressources
            sock.close()
        # Capture toute erreur de socket sans interrompre le scan
        except socket.error:
            pass
    
    # Fonction exécutée par chaque thread worker
    def worker(self):
        """Thread worker qui prend des ports de la queue"""
        # Continue tant qu'il y a des ports dans la file d'attente
        while not self.queue.empty():
            # Récupère un port de la queue
            port = self.queue.get()
            # Scanne ce port
            self.scan_port(port)
            # Indique que la tâche est terminée
            self.queue.task_done()
    
    # Méthode principale qui lance le scan avec multithreading
    def run(self):
        """Lance le scan avec multithreading"""
        # Affiche les informations de démarrage du scan
        print(f"\n[*] Scan de {self.target} en cours...")
        print(f"[*] Plage de ports: {min(self.ports)} - {max(self.ports)}")
        print(f"[*] Démarrage: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Remplit la queue avec tous les ports à scanner
        for port in self.ports:
            # Ajoute chaque port dans la file d'attente
            self.queue.put(port)
        
        # Crée une liste pour stocker les threads
        thread_list = []
        # Crée le nombre de threads spécifié
        for _ in range(self.threads):
            # Crée un nouveau thread qui exécutera la méthode worker
            thread = threading.Thread(target=self.worker)
            # Définit le thread comme daemon (se termine avec le programme principal)
            thread.daemon = True
            # Démarre le thread
            thread.start()
            # Ajoute le thread à la liste
            thread_list.append(thread)
        
        # Attend que tous les threads terminent leur travail
        for thread in thread_list:
            # join() attend que le thread se termine
            thread.join()
        
        # Affiche les statistiques finales
        print(f"\n[*] Scan terminé: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"[*] {len(self.open_ports)} port(s) ouvert(s) trouvé(s)")
        
        # Si des ports ouverts ont été trouvés
        if self.open_ports:
            print("\n[*] Résumé des ports ouverts:")
            # Trie et affiche chaque port ouvert
            for port in sorted(self.open_ports):
                print(f"    - Port {port}")
        
        # Retourne la liste des ports ouverts
        return self.open_ports

# Bloc principal qui s'exécute seulement si le script est lancé directement
if __name__ == "__main__":
    # Crée une instance du scanner avec l'adresse localhost
    # target="127.0.0.1" : scanne la machine locale
    # ports=range(1, 1025) : scanne les ports 1 à 1024
    # threads=100 : utilise 100 threads simultanés
    scanner = PortScanner(
        target="127.0.0.1",
        ports=range(1, 1025),
        threads=100
    )
    
    # Lance le scan et stocke les résultats dans open_ports
    open_ports = scanner.run()
    
    # Exemple commenté : scanner des ports spécifiques
    # scanner = PortScanner("127.0.0.1", ports=[21, 22, 80, 443, 3306, 8080])
    # scanner.run()