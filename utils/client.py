import requests

# L'adresse de ton serveur Flask
BASE_URL = "http://127.0.0.1:5000/api"

print("==================================================")
print("🚀 DEBUT DES TESTS REQUETES HTTP SUR L'API")
print("==================================================\n")

# --- TEST 1 : RECHERCHER L'UTILISATEUR "WILSON" PAR SON NOM ---
print("[Test 1] Recherche de l'étudiant 'wil'...")
try:
    # On appelle la route avec le paramètre de recherche ?q=wil
    reponse_recherche = requests.get(f"{BASE_URL}/users", params={"q": "wil"})
    
    if reponse_recherche.status_code == 200:
        utilisateurs = reponse_recherche.get_json() if hasattr(reponse_recherche, 'get_json') else reponse_recherche.json()
        if utilisateurs:
            etudiant = utilisateurs[0]
            print(f"✅ Étudiant trouvé ! Nom: {etudiant['nom']}, ID numérique: {etudiant['id']}\n")
            user_id = etudiant['id']
        else:
            print("❌ Aucun utilisateur trouvé avec ce nom.\n")
            user_id = None
    else:
        print(f"❌ Erreur Serveur (Code {reponse_recherche.status_code})\n")
        user_id = None
except Exception as e:
    print(f"❌ Impossible de contacter le serveur : {e}\n")
    user_id = None


# --- TEST 2 : CREER UN EMPRUNT AVEC LE CODE QR ---
if user_id:
    print(f"[Test 2] Tentative d'emprunt pour l'user ID {user_id} avec le QR Code 'MAT_0012'...")
    
    # Données qu'on envoie en JSON (exactement ce que ton interface ou le téléphone ferait)
    payload_emprunt = {
        "utilisateur_id": user_id,
        "code_qr": "MAT_0012"
    }
    
    reponse_emprunt = requests.post(f"{BASE_URL}/prets", json=payload_emprunt)
    
    # Récupération de la réponse
    resultat = reponse_emprunt.get_json() if hasattr(reponse_emprunt, 'get_json') else reponse_emprunt.json()
    
    if reponse_emprunt.status_code == 201:
        print("✅ " + resultat.get("message", "Emprunt réussi !"))
        print(f"   Détails du prêt retournés par l'API : {resultat.get('pret')}\n")
    else:
        # Si le script de démarrage a déjà créé le prêt, l'API va rejeter poliment la demande
        print(f"ℹ️ Réponse de l'API (Code {reponse_emprunt.status_code}) : {resultat.get('message')}\n")

print("==================================================")
print("🏁 FIN DES TESTS")
print("==================================================")

# --- TEST 3 : SIMULER LE RETOUR DU MATÉRIEL ---
print("[Test 3] L'étudiant ramène l'appareil. Scan du QR Code 'MAT_0012' pour retour...")
reponse_retour = requests.put(f"{BASE_URL}/prets/retour/MAT_0012")
print(f"-> Réponse de l'API : {reponse_retour.json().get('message')}\n")

# --- TEST 4 : TENTATIVE DE RÉ-EMPRUNT (Maintenant que c'est libre) ---
print("[Test 4] Nouvelle tentative d'emprunt pour Wilson maintenant que l'appareil est rendu...")
reponse_nouvel_emprunt = requests.post(f"{BASE_URL}/prets", json={"utilisateur_id": 1, "code_qr": "MAT_0012"})
if reponse_nouvel_emprunt.status_code == 201:
    print("✅ Réussite ! " + reponse_nouvel_emprunt.json().get("message"))
else:
    print("❌ Échec : " + reponse_nouvel_emprunt.json().get("message"))