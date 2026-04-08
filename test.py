import urllib.request
import json

# ⚠️ COLLE TA CLÉ API ICI ⚠️
API_KEY = "AIzaSyBAAk4nBNSBSlEiIMjO1bA5_V-3BjxsCdk"

# On teste le modèle 2.0 Flash officiel
URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={API_KEY}"

payload = {
    "contents": [{"parts": [{"text": "Réponds juste 'Test OK' en format JSON : {'statut': '...'}"}]}],
    "generationConfig": {
        "temperature": 0.5,
        "responseMimeType": "application/json"
    }
}

print("Envoi de la requête à Google...")

try:
    req = urllib.request.Request(
        URL, 
        data=json.dumps(payload).encode("utf-8"), 
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req) as resp:
        print("\n✅ SUCCÈS ! L'API fonctionne. Voici la réponse :")
        print(resp.read().decode("utf-8"))

except urllib.error.HTTPError as e:
    print(f"\n❌ ERREUR HTTP {e.code} rejetée par Google :")
    print(e.read().decode("utf-8"))

except Exception as e:
    print(f"\n❌ ERREUR LOCALE (Python/Réseau) : {e}")