# 🎌 Japonais Flashcard — V2.0

## 📦 Installation

```bash
pip install -r requirements.txt
python main.py
```

La DB SQLite se crée automatiquement dans `~/.japanese_flashcard/flashcards.db`.
> Votre V1 est **compatible** — la migration se fait automatiquement au premier lancement.

---

## 🆕 Nouveautés V2

### 🔤 Quiz Kana (onglet dédié — style kana.pro)
- Grille de sélection : cochez précisément les groupes (voyelles, K, S, T... dakuten, yoon)
- **4 phases d'intensité croissante** :
  - Phase 1 : QCM Kana → Romaji
  - Phase 2 : QCM Romaji → Kana
  - Phase 3 : Écriture libre (Kana → taper romaji)
  - Phase 4 : Mot composé (2 kana combinés → taper romaji)
- Résultats phase par phase avec récap final

### 🈯 Quiz Kanji (onglet dédié)
- Intégration **kanjiapi.dev** (API gratuite, internet requis)
- Sélection JLPT : N5, N4, N3, N2, N1
- Carte détaillée : kanji en grand, Onyomi, Kunyomi, significations, nombre de traits
- Navigation aléatoire + TTS

### 🎯 Quiz Principal — nouvelles options
- **Mode écriture libre** : remplace les 4 boutons par un champ de saisie romaji
  - Tolérance : shi/si, chi/ti, tsu/tu, fu/hu, etc.
- **Timer** configurable (3-60s), barre colorée (vert→orange→rouge)
- **Son automatique** après révélation de la réponse (option)
- Filtre **⭐ Focus** : réviser uniquement les mots marqués comme difficiles

### 📚 Mes Cartes — CRUD complet
- **Double-cliquer** sur une ligne pour modifier la carte
- Bouton **＋ Ajouter** pour créer une carte directement
- Bouton **🔊** par ligne pour entendre le mot (TTS)
- Bouton **⭐** pour marquer/démarquer un mot "Focus"
- Bouton **✕** pour supprimer une carte
- Filtre ⭐ Focus seul

### 📊 Statistiques — améliorations
- **Heatmap d'activité** (8 dernières semaines, style GitHub)
- **Drill-down sessions** : double-cliquez sur une session pour voir chaque mot réussi / raté
- KPI "⭐ Focus" ajouté

### ⚙️ Paramètres — étendus
- Volume SFX (ding/buzzer) + on/off
- Volume TTS
- Toggle TTS automatique post-réponse
- Toggle Timer + durée
- Affichage mode inverse (Kana / Romaji / Kana+Romaji)

### 🔔 Son Design
- ✅ **Ding** sur bonne réponse (généré en pur Python, aucun fichier audio externe)
- ❌ **Buzzer** sur mauvaise réponse
- ⏱️ Tick d'urgence en fin de timer

---

## 🧠 Système SRS (inchangé)

| Niveau | Nom | Prochain rappel |
|---|---|---|
| 0 | Nouveau | Immédiatement |
| 1 | Débutant | +1 jour |
| 2 | En cours | +3 jours |
| 3 | Intermédiaire | +7 jours |
| 4 | Avancé | +14 jours |
| 5 | Maîtrisé | +30 jours |

---

## 📁 Structure des fichiers

```
japanese_flashcard_v2/
├── main.py          ← Application principale (UI)
├── database.py      ← Couche SQLite + CRUD
├── kana_data.py     ← Hiragana + Katakana hardcodés
├── requirements.txt
└── README.md
```

---

## 🔊 TTS — Notes Windows

gTTS nécessite internet. Pour une installation propre :
```bash
pip install gTTS pygame
```

---

## 🚀 Roadmap V3 (idées)

- [ ] Génération de phrases d'exemple par IA (OpenAI / modèle local)
- [ ] Heatmap de streak quotidien avec système de points
- [ ] Onglet Grammaire (règles + quiz)
- [ ] Mode Examen Blanc JLPT (mix mots + kanji + grammaire)
- [ ] Profils multi-utilisateurs
- [ ] Reconnaissance vocale (microphone → validation)
- [ ] Exécutable .exe (PyInstaller)
