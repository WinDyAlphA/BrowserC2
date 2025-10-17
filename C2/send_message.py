#!/usr/bin/env python3
"""
Script simple pour envoyer des messages au serveur
"""

import requests
import json
import sys
import datetime

SERVER_URL = "http://192.168.122.1:5000/api/messages"

def send_message(message):
    """Envoie un message au serveur et affiche la réponse de l'agent"""
    try:
        data = {
            "message": message
        }
        
        response = requests.post(SERVER_URL, json=data)
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                # Afficher la réponse de l'agent si disponible
                auto_response = result.get("auto_response")
                if auto_response:
                    response_text = auto_response.get('text', 'Pas de réponse')
                    print(f"🤖 Agent: {response_text}")
                    
                    # Si c'est une commande navigateur, attendre la réponse navigateur
                    if "exécutée dans le navigateur" in response_text:
                        print("⏳ Attente de la réponse navigateur...")
                        wait_for_browser_response(message)
                else:
                    print(f"✅ Message envoyé: {message}")
                
                return True
            else:
                print(f"❌ Erreur: {result.get('error', 'Erreur inconnue')}")
                return False
        else:
            print(f"❌ Erreur HTTP {response.status_code}: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Erreur: Impossible de se connecter au serveur")
        print("Assurez-vous que le serveur est démarré (python3 simple_server.py)")
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def wait_for_browser_response(original_command, max_wait=10):
    """Attend la réponse navigateur pour une commande"""
    import time
    
    start_time = time.time()
    last_message_count = 0
    
    while time.time() - start_time < max_wait:
        try:
            # Récupérer les messages pour voir s'il y a une nouvelle réponse
            response = requests.get(SERVER_URL)
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    messages = result.get("messages", [])
                    current_count = len(messages)
                    
                    # Si on a de nouveaux messages
                    if current_count > last_message_count:
                        # Chercher la réponse navigateur la plus récente
                        browser_responses = [msg for msg in messages 
                                          if msg.get("is_browser_response") and 
                                          msg.get("sender") == "agent"]
                        
                        if browser_responses:
                            latest_response = browser_responses[-1]
                            print(f"🌐 Navigateur: {latest_response.get('text', 'Pas de réponse')}")
                            return True
                    
                    last_message_count = current_count
            
            time.sleep(0.5)  # Attendre 500ms avant de vérifier à nouveau
            
        except Exception as e:
            print(f"❌ Erreur lors de l'attente: {e}")
            break
    
    print("⏰ Timeout: Aucune réponse navigateur reçue")
    return False

def get_messages():
    """Récupère tous les messages du serveur"""
    try:
        response = requests.get(SERVER_URL)
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                messages = result.get("messages", [])
                print(f"📨 Messages récupérés ({len(messages)}):")
                for msg in messages:
                    timestamp = msg.get("timestamp", "")
                    text = msg.get("text", "")
                    print(f"  [{timestamp}] {text}")
                return messages
            else:
                print(f"❌ Erreur: {result.get('error', 'Erreur inconnue')}")
                return []
        else:
            print(f"❌ Erreur HTTP {response.status_code}: {response.text}")
            return []
            
    except requests.exceptions.ConnectionError:
        print("❌ Erreur: Impossible de se connecter au serveur")
        return []
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return []

def clear_messages():
    """Efface tous les messages"""
    try:
        response = requests.delete(SERVER_URL)
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✅ Messages effacés")
                return True
            else:
                print(f"❌ Erreur: {result.get('error', 'Erreur inconnue')}")
                return False
        else:
            print(f"❌ Erreur HTTP {response.status_code}: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Erreur: Impossible de se connecter au serveur")
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def interactive_mode():
    """Mode interactif pour envoyer des messages"""
    print("Mode interactif - Envoi de messages")
    print("Commandes spéciales:")
    print("  /list - Afficher tous les messages")
    print("  /clear - Effacer tous les messages")
    print("  /quit - Quitter")
    print("-" * 50)
    
    while True:
        try:
            message = input("Message > ")
            
            if message.lower() == "/quit":
                break
            elif message.lower() == "/list":
                get_messages()
            elif message.lower() == "/clear":
                clear_messages()
            elif message.strip():
                send_message(message)
                
        except KeyboardInterrupt:
            break
        except EOFError:
            break
    
    print("Au revoir!")

def main():
    """Fonction principale"""
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "list":
            get_messages()
        elif command == "clear":
            clear_messages()
        else:
            # Envoyer le message
            message = " ".join(sys.argv[1:])
            send_message(message)
    else:
        # Mode interactif
        interactive_mode()

if __name__ == "__main__":
    main()

