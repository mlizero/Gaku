# 🎌 Japonais Flashcard — v1.0

Application desktop de révision du vocabulaire japonais avec système SRS personnalisé.

---

## 📦 Installation

### Prérequis
- Python 3.10 ou supérieur
- pip à jour

### 1. Cloner / copier les fichiers
```
japanese_flashcard/
├── main.py
├── database.py
├── requirements.txt
└── README.md
```

### 2. Installer les dépendances
```bash
pip install -r requirements.txt
```

> **Note Windows** : Si PyQt6 pose problème, essayez `pip install PyQt6 --upgrade`

### 3. Lancer l'application
```bash
python main.py
```

La base de données SQLite est créée automatiquement dans :
- **Windows** : `C:\Users\<vous>\.japanese_flashcard\flashcards.db`
- **macOS/Linux** : `~/.japanese_flashcard/flashcards.db`

---

## 📥 Importer vos mots

1. Exportez votre Google Sheet en CSV (`Fichier > Télécharger > CSV`)
2. Allez dans l'onglet **Importer**
3. Cliquez **Parcourir** et sélectionnez votre fichier
4. Cliquez **Importer**

L'application reconnaît automatiquement les colonnes suivantes (noms flexibles) :

| Champ interne | Noms de colonnes acceptés |
|---|---|
| kana | kana, hiragana, katakana |
| kanji | kanji |
| romaji | romaji, romanji |
| traduction | traduction, translation, français, meaning |
| famille | famille, type, category, catégorie |
| sens_exemple | sens, exemple, example, note |

---

## 🎮 Fonctionnalités — v1.0

### 🎯 Quiz
- **Mode Smart SRS** : priorité aux cartes dues à la révision
- **Mode Aléatoire** : mélange total
- **Mode Mort Subite** : la session s'arrête au premier faux
- **Smart Distractors** : les mauvaises réponses sont du même type (famille)
- **Direction inverse** : 🇫🇷 → 🇯🇵 pour varier la révision
- **TTS (Synthèse vocale)** : bouton 🔊 pour entendre le mot

### 📚 Mes Cartes
- Voir toutes ses cartes avec filtres (famille, niveau, recherche)
- Modifier manuellement le niveau SRS d'une carte
- Remettre une carte à "Nouveau" ou la marquer "Maîtrisée" en un clic

### 📊 Statistiques
- KPIs (total, cartes dues, maîtrisées, nouvelles)
- Barre de progression globale
- Distribution par niveau SRS (graphique)
- Distribution par famille (graphique)
- Historique des sessions récentes

### 📥 Importation
- CSV (UTF-8, Latin-1, Windows-1252)
- Excel .xlsx (nécessite `openpyxl`)
- Détection automatique des colonnes
- Pas de doublons (vérification kana+traduction)

---

## 🧠 Système SRS

| Niveau | Nom | Prochaine révision |
|--------|-----|-------------------|
| 0 | Nouveau | Immédiatement |
| 1 | Débutant | +1 jour |
| 2 | En cours | +3 jours |
| 3 | Intermédiaire | +7 jours |
| 4 | Avancé | +14 jours |
| 5 | Maîtrisé | +30 jours |

- **Réponse correcte** → niveau +1
- **Réponse fausse** → niveau -1 (minimum 0)
- Les cartes maîtrisées reviennent tous les 30 jours

---

## 🚀 Roadmap (prochaines versions)

- [ ] Mode écriture libre (sans QCM)
- [ ] Quiz Hiragana/Katakana pur (comme kana.pro)
- [ ] Intégration API kanjiapi.dev (révision JLPT)
- [ ] Export des statistiques en CSV
- [ ] Thème clair
- [ ] Édition des cartes depuis l'interface

---

## 🔊 TTS — Prérequis audio

### gTTS (recommandé, meilleure prononciation japonaise)
```bash
pip install gTTS
```
Nécessite une connexion internet au moment de la lecture.

**Linux** : installer un lecteur MP3 :
```bash
sudo apt install mpg321   # ou mpg123, ou vlc
```

### pyttsx3 (fallback hors-ligne)
```bash
pip install pyttsx3
```
La qualité de la voix japonaise dépend des voix installées sur votre OS.
