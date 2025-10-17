#!/usr/bin/env python3
"""
Script de démarrage robuste pour le serveur de messages
Gère les redémarrages automatiques en cas d'erreur
"""

import subprocess
import time
import sys
import signal
import os

def signal_handler(sig, frame):
    """Gestionnaire pour l'arrêt propre du serveur"""
    print('\nArrêt du serveur...')
    sys.exit(0)

def start_server():
    """Démarre le serveur avec redémarrage automatique"""
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    restart_count = 0
    max_restarts = 10
    
    while restart_count < max_restarts:
        try:
            print(f"Démarrage du serveur (tentative {restart_count + 1}/{max_restarts})...")
            
            # Démarrer le serveur
            process = subprocess.Popen([sys.executable, 'simple_server.py'])
            
            # Attendre que le processus se termine
            return_code = process.wait()
            
            if return_code == 0:
                print("Serveur arrêté normalement")
                break
            else:
                restart_count += 1
                print(f"Le serveur s'est arrêté avec le code {return_code}")
                
                if restart_count < max_restarts:
                    print(f"Redémarrage dans 3 secondes...")
                    time.sleep(3)
                else:
                    print("Nombre maximum de redémarrages atteint")
                    break
                    
        except KeyboardInterrupt:
            print("\nArrêt demandé par l'utilisateur")
            if 'process' in locals():
                process.terminate()
            break
        except Exception as e:
            restart_count += 1
            print(f"Erreur lors du démarrage: {e}")
            
            if restart_count < max_restarts:
                print(f"Redémarrage dans 5 secondes...")
                time.sleep(5)
            else:
                print("Nombre maximum de redémarrages atteint")
                break

if __name__ == '__main__':
    start_server()

