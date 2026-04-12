"""
phrase_generator.py — Gaku V3 : Génération de phrases de contexte 100% IA
Moteur : Google Gemini API (Modèle Gemini 3.1 Flash-Lite)
"""
import json
from urllib import request as urllib_request
from urllib.error import HTTPError
from PyQt6.QtCore import QThread, pyqtSignal

# ⚠️ COLLE TA CLÉ API GEMINI ICI ⚠️
GEMINI_API_KEY = "AIzaSyBAAk4nBNSBSlEiIMjO1bA5_V-3BjxsCdk"

# La vraie URL à jour : v1beta + gemini-3.1-flash-lite-preview
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite-preview:generateContent?key={GEMINI_API_KEY}"

def _call_gemini_api(word: dict) -> dict | None:
    kana = word.get("kana", "")
    trad = word.get("traduction", "")
    romaji = word.get("romaji", "")
    famille = word.get("famille", "")

    prompt = f"""Tu es un professeur de japonais natif. Crée une phrase pour faire deviner ce mot à un élève de niveau JLPT N5/N4.
Mot cible : {kana} ({romaji})
Sens : {trad}
Catégorie : {famille}

Règles OBLIGATOIRES :
1. Fais une phrase japonaise très simple et naturelle.
2. Utilise le mot cible. Tu PEUX le conjuguer ou l'accorder si la grammaire l'exige.
3. Renvoie UNIQUEMENT un objet JSON valide avec exactement ces 5 clés :
   - "phrase_kanji": La phrase avec des Kanji (niveau JLPT N5/N4).
   - "phrase_kana": La MÊME phrase, mais EXCLUSIVEMENT en Hiragana/Katakana (zéro kanji).
   - "phrase_trou_kanji": La phrase en kanji où le mot cible est remplacé par "＿＿＿＿".
   - "phrase_trou_kana": La phrase en kana où le mot cible est remplacé par "＿＿＿＿".
   - "traduction": La traduction française.

Ne réponds rien d'autre que le JSON."""

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.5,
            "responseMimeType": "application/json"
        }
    }

    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib_request.Request(
            GEMINI_API_URL, 
            data=data, 
            headers={"Content-Type": "application/json"}, 
            method="POST",
        )
        with urllib_request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode("utf-8"))

        content = result["candidates"][0]["content"]["parts"][0]["text"].strip()
        
        if content.startswith("```json"): 
            content = content[7:]
        if content.endswith("```"): 
            content = content[:-3]
            
        parsed = json.loads(content.strip())
        
        p_kanji = parsed.get("phrase_kanji", "")
        p_kana = parsed.get("phrase_kana", "")
        pt_kanji = parsed.get("phrase_trou_kanji", p_kanji.replace(kana, "＿＿＿＿"))
        pt_kana = parsed.get("phrase_trou_kana", p_kana.replace(kana, "＿＿＿＿"))

        return {
            "phrase_kanji": p_kanji,
            "phrase_kana": p_kana,
            "phrase_trou_kanji": pt_kanji,
            "phrase_trou_kana": pt_kana,
            "traduction": parsed.get("traduction", ""),
            "target_word": kana,
            "target_trad": trad,
        }
    except HTTPError as e:
        error_details = e.read().decode("utf-8")
        print(f"[Gemini API Error] HTTP {e.code}: {e.reason}")
        print(f"Détails de Google : {error_details}")
        
        if e.code == 429:
            return {"error_type": "429"}
        return {"error_type": "network"}
    except Exception as e:
        print(f"[Gemini API Error] {e}")
        return {"error_type": "network"}

class PhraseGeneratorThread(QThread):
    result_ready = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, word: dict, parent=None):
        super().__init__(parent)
        self.word = word

    def run(self):
        result = _call_gemini_api(self.word)
        
        if result and "error_type" not in result:
            self.result_ready.emit(result)
        elif result and result.get("error_type") == "429":
            self.error.emit("429")
        else:
            self.error.emit("network")

def get_groq_api_key() -> str: return GEMINI_API_KEY
def set_groq_api_key(key: str): pass