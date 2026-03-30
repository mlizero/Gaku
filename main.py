"""
main.py — Application Japonais Flashcard & Quiz Intelligent
Stack  : Python 3.10+ | PyQt6 | SQLite
Lancer : python main.py
"""

import os
import sys
import random
from pathlib import Path
from datetime import datetime

from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QSettings
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QBrush, QIcon
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QFormLayout, QLabel, QPushButton, QComboBox, QSpinBox, QLineEdit,
    QTableWidget, QTableWidgetItem, QTabWidget, QProgressBar,
    QFileDialog, QMessageBox, QStackedWidget, QFrame, QScrollArea,
    QHeaderView, QSizePolicy, QAbstractItemView, QDialog, QDialogButtonBox,
)

import database as db

# ══════════════════════════════════════════════════════════════════════════════
# CONSTANTES & STYLES
# ══════════════════════════════════════════════════════════════════════════════

BG         = "#1a1a2e"
BG2        = "#16213e"
BG3        = "#0f3460"
ACCENT     = "#e94560"
ACCENT2    = "#1a6b5a"
TEXT       = "#e0e0e0"
TEXT_DIM   = "#808090"
GREEN      = "#4caf50"
RED        = "#f44336"
ORANGE     = "#ff9800"

LEVEL_COLORS = ["#e94560", "#ff6b35", "#ffd700", "#9ccc65", "#4caf50", "#00bcd4"]

APP_STYLE = f"""
QMainWindow, QDialog {{ background-color: {BG}; color: {TEXT}; }}
QWidget {{ background-color: {BG}; color: {TEXT}; font-family: 'Segoe UI', 'Noto Sans', Arial; font-size: 14px; }}
QTabWidget::pane {{ border: 1px solid #3d3d5c; border-radius: 8px; margin-top: -1px; }}
QTabBar::tab {{ background: {BG2}; color: {TEXT_DIM}; padding: 10px 22px; border-radius: 6px 6px 0 0; margin-right: 2px; }}
QTabBar::tab:selected {{ background: {BG3}; color: {ACCENT}; font-weight: bold; }}
QTabBar::tab:hover {{ color: {TEXT}; }}
QPushButton {{
    background-color: {BG3}; color: {TEXT}; border: none;
    padding: 9px 18px; border-radius: 7px; font-size: 14px;
}}
QPushButton:hover {{ background-color: #1a4a80; }}
QPushButton:pressed {{ background-color: {ACCENT}; }}
QPushButton:disabled {{ background-color: #2a2a3e; color: {TEXT_DIM}; }}
QLineEdit, QComboBox, QSpinBox {{
    background-color: {BG2}; border: 1px solid #3d3d5c;
    border-radius: 7px; padding: 8px 10px; color: {TEXT};
}}
QComboBox::drop-down {{ border: none; width: 24px; }}
QComboBox::down-arrow {{ border: none; }}
QComboBox QAbstractItemView {{
    background-color: {BG2}; border: 1px solid #3d3d5c;
    selection-background-color: {BG3}; color: {TEXT};
}}
QTableWidget {{
    background-color: {BG2}; border: 1px solid #3d3d5c;
    border-radius: 6px; gridline-color: #2a2a4e;
    selection-background-color: {BG3};
}}
QTableWidget::item {{ padding: 6px; }}
QHeaderView::section {{
    background-color: {BG3}; color: {TEXT}; padding: 8px;
    border: none; font-weight: bold;
}}
QScrollBar:vertical {{ background: {BG2}; width: 8px; border-radius: 4px; }}
QScrollBar::handle:vertical {{ background: #3d3d5c; border-radius: 4px; min-height: 20px; }}
QProgressBar {{
    background-color: {BG2}; border: 1px solid #3d3d5c;
    border-radius: 5px; text-align: center; color: {TEXT};
}}
QProgressBar::chunk {{ background-color: {ACCENT}; border-radius: 5px; }}
QFrame#card {{
    background-color: {BG2}; border-radius: 16px;
    border: 1px solid #3d3d5c;
}}
QFrame#separator {{ background-color: #3d3d5c; max-height: 1px; }}
QLabel#title {{ font-size: 22px; font-weight: bold; color: {ACCENT}; }}
QLabel#kana  {{ font-size: 58px; font-weight: bold; color: {TEXT}; }}
QLabel#kanji {{ font-size: 26px; color: #a0a0c0; }}
QLabel#romaji {{ font-size: 20px; color: {TEXT_DIM}; font-style: italic; }}
"""

BTN_ANSWER_STYLE = f"""
    QPushButton {{
        background-color: {BG2}; color: {TEXT};
        border: 2px solid #3d3d5c; border-radius: 10px;
        padding: 14px 18px; font-size: 15px; text-align: left;
    }}
    QPushButton:hover {{ border-color: {ACCENT}; background-color: #1a2a4e; }}
    QPushButton:disabled {{ background-color: {BG2}; color: {TEXT}; }}
"""
BTN_ANSWER_CORRECT = f"""
    QPushButton {{
        background-color: #1a4a2a; border: 2px solid {GREEN};
        border-radius: 10px; padding: 14px 18px;
        font-size: 15px; text-align: left; color: #81c784;
    }}
"""
BTN_ANSWER_WRONG = f"""
    QPushButton {{
        background-color: #4a1a1a; border: 2px solid {RED};
        border-radius: 10px; padding: 14px 18px;
        font-size: 15px; text-align: left; color: #ef9a9a;
    }}
"""


# ══════════════════════════════════════════════════════════════════════════════
# THREAD TTS
# ══════════════════════════════════════════════════════════════════════════════

class TTSThread(QThread):
    error_signal = pyqtSignal(str)

    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        self.text = text

    def run(self):
        # Essai 1 : gTTS avec Pygame (Son invisible en arrière-plan)
        try:
            from gtts import gTTS
            import tempfile
            import os
            import time
            import pygame

            tts = gTTS(text=self.text, lang="ja")
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
                fname = f.name
            tts.save(fname)

            # Lecture silencieuse avec Pygame
            pygame.mixer.init()
            pygame.mixer.music.load(fname)
            pygame.mixer.music.play()

            # On attend que le son finisse de jouer avant de supprimer le fichier
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)

            pygame.mixer.quit()
            
            # Nettoyage sécurisé
            try:
                os.unlink(fname)
            except PermissionError:
                pass # Si Windows bloque encore le fichier, on l'ignore
            return

        except Exception as e:
            print("Erreur gTTS/Pygame:", e)
            pass

        # Essai 2 : Fallback sur pyttsx3 (voix robotique de l'OS)
        try:
            import pyttsx3
            engine = pyttsx3.init()
            for v in engine.getProperty("voices"):
                if "japanese" in v.name.lower() or "ja" in v.id.lower():
                    engine.setProperty("voice", v.id)
                    break
            engine.say(self.text)
            engine.runAndWait()
        except Exception as e:
            self.error_signal.emit(
                "TTS indisponible. Vérifiez que pygame et gTTS sont installés."
            )


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS UI
# ══════════════════════════════════════════════════════════════════════════════

def h_sep():
    f = QFrame()
    f.setObjectName("separator")
    f.setFrameShape(QFrame.Shape.HLine)
    return f


def lbl(text, style="", parent=None):
    l = QLabel(text, parent)
    if style:
        l.setStyleSheet(style)
    return l


def card_frame():
    f = QFrame()
    f.setObjectName("card")
    return f


def level_badge(level: int) -> QLabel:
    color = LEVEL_COLORS[min(level, 5)]
    name  = db.LEVEL_NAMES[min(level, 5)]
    b = QLabel(f"  {name}  ")
    b.setStyleSheet(
        f"background-color:{color}33; color:{color}; border: 1px solid {color};"
        f"border-radius:10px; padding:3px 8px; font-size:12px; font-weight:bold;"
    )
    return b


# ══════════════════════════════════════════════════════════════════════════════
# QUIZ : ÉCRAN DE CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

class QuizConfigWidget(QWidget):
    start_quiz = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.setSpacing(24)
        root.setContentsMargins(40, 40, 40, 40)

        # Titre
        t = QLabel("🎯  Nouvelle Session de Quiz")
        t.setObjectName("title")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(t)

        root.addWidget(h_sep())

        # Carte de config
        card = card_frame()
        cl = QGridLayout(card)
        cl.setSpacing(14)
        cl.setContentsMargins(30, 30, 30, 30)

        def row(label, widget, r):
            lb = QLabel(label)
            lb.setStyleSheet(f"color:{TEXT_DIM};")
            cl.addWidget(lb, r, 0)
            cl.addWidget(widget, r, 1)

        self.famille_cb = QComboBox(); self.famille_cb.setMinimumWidth(220)
        self.mode_cb    = QComboBox()
        self.mode_cb.addItems(["🧠 Smart SRS (priorité aux cartes dues)",
                                "🎲 Aléatoire",
                                "💀 Mort Subite (stop au premier faux)"])
        self.size_sp    = QSpinBox(); self.size_sp.setRange(5, 500); self.size_sp.setValue(20); self.size_sp.setSingleStep(5)
        self.dir_cb     = QComboBox()
        self.dir_cb.addItems(["🇯🇵 → 🇫🇷   Japonais → Français",
                               "🇫🇷 → 🇯🇵   Français → Japonais"])

        row("Famille / Type :", self.famille_cb, 0)
        row("Mode :",            self.mode_cb,    1)
        row("Nombre de mots :",  self.size_sp,    2)
        row("Direction :",       self.dir_cb,     3)

        root.addWidget(card)

        # Bouton start
        btn = QPushButton("▶   Démarrer")
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {ACCENT}; color: white;
                font-size: 17px; font-weight: bold;
                padding: 14px 50px; border-radius: 10px;
            }}
            QPushButton:hover {{ background-color: #c73550; }}
        """)
        btn.clicked.connect(self._emit)
        root.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # Infos DB (On crée info_lbl en premier)
        self.info_lbl = QLabel("")
        self.info_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;")
        self.info_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.info_lbl)
        
        # MAINTENANT on peut appeler ces méthodes en toute sécurité
        self.refresh_familles() 
        self._update_info()

    def refresh_familles(self):
        self.famille_cb.clear()
        self.famille_cb.addItem("✨ Tous les mots")
        for f in db.get_familles():
            self.famille_cb.addItem(f)
        self._update_info()

    def _update_info(self):
        total = db.count_words()
        stats = db.get_stats()
        due   = stats.get("due_today", 0)
        self.info_lbl.setText(f"{total} mots en base  •  {due} cartes à réviser aujourd'hui")

    def _emit(self):
        t = self.famille_cb.currentText()
        famille = None if t.startswith("✨") else t
        mode_map = {0: "smart", 1: "random", 2: "infini"}
        self.start_quiz.emit({
            "famille": famille,
            "mode":    mode_map[self.mode_cb.currentIndex()],
            "size":    self.size_sp.value(),
            "reverse": self.dir_cb.currentIndex() == 1,
        })


# ══════════════════════════════════════════════════════════════════════════════
# QUIZ : SESSION
# ══════════════════════════════════════════════════════════════════════════════

class QuizSessionWidget(QWidget):
    session_ended = pyqtSignal(dict)

    def __init__(self, config: dict, parent=None):
        super().__init__(parent)
        self.config    = config
        self.words     = []
        self.cur       = 0
        self.correct   = 0
        self.answered  = False
        self.session_id= None
        self.is_infini = config["mode"] == "infini"
        self._tts      = None
        self._build()
        self._load_words()

    # ── Build UI ──────────────────────────────────────────────────────────────

    def _build(self):
        root = QVBoxLayout(self)
        root.setSpacing(12)
        root.setContentsMargins(20, 16, 20, 16)

        # Top bar
        top = QHBoxLayout()
        self.btn_quit = QPushButton("✕ Quitter")
        self.btn_quit.setFixedWidth(110)
        self.btn_quit.clicked.connect(self._end)
        top.addWidget(self.btn_quit)

        self.progress = QProgressBar()
        self.progress.setFixedHeight(18)
        top.addWidget(self.progress)

        self.score_lbl = QLabel("✓ 0  ✗ 0")
        self.score_lbl.setStyleSheet("font-size:15px; font-weight:bold;")
        self.score_lbl.setFixedWidth(120)
        self.score_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        top.addWidget(self.score_lbl)
        root.addLayout(top)

        # ── Carte ─────────────────────────────────────────────────────────────
        self.card = card_frame()
        self.card.setMinimumHeight(210)
        cl = QVBoxLayout(self.card)
        cl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.setSpacing(6)

        self.famille_lbl = QLabel("")
        self.famille_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.famille_lbl.setStyleSheet(
            f"font-size:11px; color:{ACCENT}; font-weight:bold; letter-spacing:2px;"
        )
        cl.addWidget(self.famille_lbl)

        self.main_lbl = QLabel("")
        self.main_lbl.setObjectName("kana")
        self.main_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_lbl.setWordWrap(True)
        cl.addWidget(self.main_lbl)

        self.second_lbl = QLabel("")
        self.second_lbl.setObjectName("kanji")
        self.second_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.addWidget(self.second_lbl)

        self.third_lbl = QLabel("")
        self.third_lbl.setObjectName("romaji")
        self.third_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.addWidget(self.third_lbl)

        # TTS
        tts_row = QHBoxLayout()
        self.btn_tts = QPushButton("🔊")
        self.btn_tts.setFixedSize(60, 60)
        self.btn_tts.setStyleSheet("""
            font-size: 34px; 
            background-color: #16213e; 
            border: 1px solid #3d3d5c; 
            border-radius: 10px;
        """)
        self.btn_tts.setToolTip("Écouter la prononciation")
        self.btn_tts.clicked.connect(self._play_tts)
        tts_row.addWidget(self.btn_tts, alignment=Qt.AlignmentFlag.AlignCenter)
        cl.addLayout(tts_row)

        root.addWidget(self.card)

        # ── Réponses (2×2) ────────────────────────────────────────────────────
        ans_widget = QWidget()
        ans_grid   = QGridLayout(ans_widget)
        ans_grid.setSpacing(10)

        self.ans_btns   = []
        self.correct_idx = -1
        for i in range(4):
            btn = QPushButton()
            btn.setMinimumHeight(62)
            btn.setStyleSheet(BTN_ANSWER_STYLE)
            btn.clicked.connect(lambda _, idx=i: self._answer(idx))
            ans_grid.addWidget(btn, i // 2, i % 2)
            self.ans_btns.append(btn)
        root.addWidget(ans_widget)

        # ── Feedback ──────────────────────────────────────────────────────────
        self.feedback = QLabel("")
        self.feedback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.feedback.setWordWrap(True)
        self.feedback.setStyleSheet("font-size:13px;")
        root.addWidget(self.feedback)

        self.btn_next = QPushButton("Suivant  →")
        self.btn_next.setStyleSheet(f"""
            QPushButton {{
                background-color: {BG3}; font-size:15px; font-weight:bold;
                padding:10px 40px; border-radius:8px;
            }}
        """)
        self.btn_next.setVisible(False)
        self.btn_next.clicked.connect(self._next)
        root.addWidget(self.btn_next, alignment=Qt.AlignmentFlag.AlignCenter)

    # ── Logique quiz ──────────────────────────────────────────────────────────

    def _load_words(self):
        cfg = self.config
        limit = 500 if self.is_infini else cfg["size"]
        self.words = list(db.get_words_for_session(cfg["famille"], limit, cfg["mode"]))
        random.shuffle(self.words)

        if not self.words:
            QMessageBox.warning(self, "Aucun mot",
                "Aucun mot disponible pour ces paramètres.\n"
                "Importez d'abord des données dans l'onglet Import.")
            self.session_ended.emit({"total": 0, "correct": 0, "pct": 0})
            return

        self.session_id = db.create_session(cfg["mode"], cfg.get("famille") or "all")
        self._update_progress()
        self._show_q()

    def _show_q(self):
        if self.cur >= len(self.words):
            if self.is_infini:
                random.shuffle(self.words)
                self.cur = 0
            else:
                self._end()
                return

        self.answered = False
        word = self.words[self.cur]
        rev  = self.config.get("reverse", False)

        self.famille_lbl.setText((word["famille"] or "").upper())

        # Distracteurs
        dist = db.get_distractors(word, count=3)

        if not rev:
            # Mode normal : JP -> FR
            self.main_lbl.setStyleSheet("font-size:58px; font-weight:bold; color:#ffffff;")
            self.main_lbl.setText(word["kana"] or "")
            self.second_lbl.setText(word["kanji"] or "")
            self.third_lbl.setText(word["romaji"] or "")
            
            self.second_lbl.setVisible(True)
            self.third_lbl.setVisible(True)
            self.btn_tts.setVisible(True) # TTS visible
            self.btn_tts.setEnabled(True)

            correct_txt = word["traduction"]
            wrongs      = [d["traduction"] for d in dist]
        else:
            # Mode inverse : FR -> JP
            self.main_lbl.setStyleSheet("font-size:36px; font-weight:bold; color:#ffffff;")
            self.main_lbl.setText(word["traduction"] or "")
            
            # Cacher les labels vides et le TTS pour ne pas tricher
            self.second_lbl.setVisible(False)
            self.third_lbl.setVisible(False)
            self.btn_tts.setVisible(False)

            # Lire les paramètres pour les boutons de réponse
            from PyQt6.QtCore import QSettings
            settings = QSettings("JapaneseApp", "Flashcards")
            disp_mode = settings.value("reverse_display", 0, type=int)

            def format_choice(w):
                if disp_mode == 0: return w["kana"]
                elif disp_mode == 1: return w["romaji"]
                else: return f"{w['kana']} ({w['romaji']})"

            correct_txt = format_choice(word)
            wrongs      = [format_choice(d) for d in dist]

        choices = [correct_txt] + wrongs[:3]
        while len(choices) < 4:
            choices.append("—")
        random.shuffle(choices)
        self.correct_idx = choices.index(correct_txt)

        for btn, ans in zip(self.ans_btns, choices):
            btn.setText(ans)
            btn.setEnabled(True)
            btn.setStyleSheet(BTN_ANSWER_STYLE)

        self.feedback.setText("")
        self.btn_next.setVisible(False)

    def _answer(self, idx: int):
        if self.answered:
            return
        self.answered = True
        word    = self.words[self.cur]
        ok      = (idx == self.correct_idx)
        if ok:
            self.correct += 1

        db.update_word_after_answer(word["id"], ok)
        if self.session_id:
            db.add_session_detail(self.session_id, word["id"], ok)

        # Colorisation des boutons
        for i, btn in enumerate(self.ans_btns):
            btn.setEnabled(False)
            if i == self.correct_idx:
                btn.setStyleSheet(BTN_ANSWER_CORRECT)
            elif i == idx and not ok:
                btn.setStyleSheet(BTN_ANSWER_WRONG)

        # ── NOUVEAU : Révéler la carte en mode Inverse ──
        rev = self.config.get("reverse", False)
        if rev:
            self.main_lbl.setText(word["kana"] or "")
            self.main_lbl.setStyleSheet("font-size:58px; font-weight:bold; color:#ffffff;")
            self.second_lbl.setText(word["kanji"] or "")
            self.second_lbl.setVisible(True)
            self.third_lbl.setText(word["romaji"] or "")
            self.third_lbl.setVisible(True)
            self.btn_tts.setVisible(True) # Réafficher le TTS pour l'écouter !

        # Feedback
        old_lvl = word["niveau_maitrise"]
        new_lvl = min(old_lvl + 1, 5) if ok else max(old_lvl - 1, 0)
        if ok:
            self.feedback.setText(f"✅  Correct !   Niveau {old_lvl} → {new_lvl}")
            self.feedback.setStyleSheet(f"font-size:13px; color:{GREEN};")
        else:
            trad = word["traduction"] if not rev else word["kana"]
            self.feedback.setText(
                f"❌  Faux.  Bonne réponse : «{trad}»   Niveau {old_lvl} → {new_lvl}"
            )
            self.feedback.setStyleSheet(f"font-size:13px; color:{RED};")

        self._update_progress()

        if self.is_infini and not ok:
            QTimer.singleShot(2200, self._end)
            return

        self.btn_next.setVisible(True)

    def _next(self):
        self.cur += 1
        self._update_progress()
        self._show_q()

    def _update_progress(self):
        total = len(self.words)
        done  = self.cur
        wrong = done - self.correct
        if self.is_infini:
            self.progress.setRange(0, 0)
        else:
            self.progress.setRange(0, total)
            self.progress.setValue(done)
            self.progress.setFormat(f"  {done} / {total}")
        self.score_lbl.setText(f"✓ {self.correct}   ✗ {wrong}")

    def _play_tts(self):
        if self.cur >= len(self.words):
            return
        text = self.words[self.cur]["kana"] or self.words[self.cur]["kanji"] or ""
        if not text:
            return
        if self._tts and self._tts.isRunning():
            return
        self._tts = TTSThread(text)
        self._tts.error_signal.connect(lambda m: self.feedback.setText(m))
        self._tts.start()

    def _end(self):
        total = self.cur
        pct   = round(self.correct / total * 100) if total else 0
        if self.session_id:
            db.finish_session(self.session_id, total, self.correct)
        self.session_ended.emit({"total": total, "correct": self.correct, "pct": pct})


# ══════════════════════════════════════════════════════════════════════════════
# QUIZ : WIDGET PRINCIPAL (config → session)
# ══════════════════════════════════════════════════════════════════════════════

class QuizWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.stack   = QStackedWidget()
        self.session = None

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.stack)

        self.config_w = QuizConfigWidget()
        self.config_w.start_quiz.connect(self._start)
        self.stack.addWidget(self.config_w)

    def _start(self, cfg: dict):
        if self.session:
            self.stack.removeWidget(self.session)
            self.session.deleteLater()
        self.session = QuizSessionWidget(cfg)
        self.session.session_ended.connect(self._on_end)
        self.stack.addWidget(self.session)
        self.stack.setCurrentWidget(self.session)

    def _on_end(self, res: dict):
        total, correct, pct = res["total"], res["correct"], res["pct"]
        if total > 0:
            emoji = "🏆" if pct >= 80 else "📚" if pct >= 60 else "💪"
            QMessageBox.information(
                self, "Session terminée",
                f"{emoji}  Score : {correct}/{total}  ({pct}%)\n\n"
                + ("Excellent !" if pct >= 80 else "Continue ainsi !" if pct >= 60 else "Reviens demain !")
            )
        self.config_w.refresh_familles()
        self.stack.setCurrentWidget(self.config_w)

    def refresh(self):
        self.config_w.refresh_familles()


# ══════════════════════════════════════════════════════════════════════════════
# ONGLET : MES CARTES
# ══════════════════════════════════════════════════════════════════════════════

class CardsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()
        self.refresh()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        # Titre
        t = QLabel("📚  Mes Cartes")
        t.setObjectName("title")
        root.addWidget(t)

        root.addWidget(h_sep())

        # Barre de filtres
        bar = QHBoxLayout()
        bar.setSpacing(8)

        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍  Rechercher kana, kanji, traduction…")
        self.search.setMinimumWidth(250)
        self.search.textChanged.connect(self.refresh)
        bar.addWidget(self.search, 2)

        self.fam_cb = QComboBox()
        self.fam_cb.setMinimumWidth(160)
        self.fam_cb.currentTextChanged.connect(self.refresh)
        bar.addWidget(self.fam_cb, 1)

        self.level_cb = QComboBox()
        self.level_cb.addItem("Tous les niveaux")
        for lvl, name in db.LEVEL_NAMES.items():
            self.level_cb.addItem(f"Niveau {lvl} – {name}", lvl)
        self.level_cb.currentIndexChanged.connect(self.refresh)
        bar.addWidget(self.level_cb, 1)

        self.count_lbl = QLabel("")
        self.count_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;")
        bar.addWidget(self.count_lbl)

        root.addLayout(bar)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["Kana", "Kanji", "Romaji", "Traduction", "Famille", "Niveau", "Actions"]
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        root.addWidget(self.table)

    def _refresh_familles(self):
        prev = self.fam_cb.currentText()
        self.fam_cb.blockSignals(True)
        self.fam_cb.clear()
        self.fam_cb.addItem("Toutes les familles")
        for f in db.get_familles():
            self.fam_cb.addItem(f)
        idx = self.fam_cb.findText(prev)
        if idx >= 0:
            self.fam_cb.setCurrentIndex(idx)
        self.fam_cb.blockSignals(False)

    def refresh(self):
        self._refresh_familles()
        fam_text = self.fam_cb.currentText()
        famille  = None if fam_text.startswith("Toutes") else fam_text
        search   = self.search.text().strip()
        words    = db.get_all_words(famille=famille, search=search or None)

        # Filtre niveau
        lvl_idx = self.level_cb.currentIndex()
        if lvl_idx > 0:
            lvl_val = self.level_cb.itemData(lvl_idx)
            words   = [w for w in words if w["niveau_maitrise"] == lvl_val]

        self.count_lbl.setText(f"{len(words)} mot(s)")
        self.table.setRowCount(len(words))

        for r, w in enumerate(words):
            self.table.setRowHeight(r, 42)
            level = w["niveau_maitrise"]
            color = LEVEL_COLORS[min(level, 5)]

            def cell(text):
                item = QTableWidgetItem(str(text) if text else "")
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                return item

            self.table.setItem(r, 0, cell(w["kana"]))
            self.table.setItem(r, 1, cell(w["kanji"]))
            self.table.setItem(r, 2, cell(w["romaji"]))
            self.table.setItem(r, 3, cell(w["traduction"]))
            self.table.setItem(r, 4, cell(w["famille"]))

            lvl_item = QTableWidgetItem(f"  {level} – {db.LEVEL_NAMES[level]}")
            lvl_item.setForeground(QColor(color))
            lvl_item.setFlags(lvl_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(r, 5, lvl_item)

            # Boutons actions dans la cellule
            action_w = QWidget()
            aw_lay   = QHBoxLayout(action_w)
            aw_lay.setContentsMargins(4, 2, 4, 2)
            aw_lay.setSpacing(4)

            def make_reset(wid):
                def f():
                    db.set_word_level(wid, 0)
                    self.refresh()
                return f

            def make_master(wid):
                def f():
                    db.set_word_level(wid, 5)
                    self.refresh()
                return f

            def make_level_picker(wid, current):
                def f():
                    dlg = LevelPickerDialog(wid, current, self)
                    dlg.level_changed.connect(lambda: self.refresh())
                    dlg.exec()
                return f

            btn_r = QPushButton("↩ Reset")
            btn_r.setFixedHeight(26)
            btn_r.setStyleSheet(f"background-color:{RED}33; color:{RED}; font-size:12px; padding:2px 6px;")
            btn_r.clicked.connect(make_reset(w["id"]))

            btn_m = QPushButton("⭐ Maître")
            btn_m.setFixedHeight(26)
            btn_m.setStyleSheet(f"background-color:{GREEN}33; color:{GREEN}; font-size:12px; padding:2px 6px;")
            btn_m.clicked.connect(make_master(w["id"]))

            btn_e = QPushButton("✎")
            btn_e.setFixedSize(26, 26)
            btn_e.setStyleSheet(f"background-color:{BG3}; font-size:13px; padding:0;")
            btn_e.clicked.connect(make_level_picker(w["id"], level))

            for b in (btn_r, btn_m, btn_e):
                aw_lay.addWidget(b)

            self.table.setCellWidget(r, 6, action_w)


class LevelPickerDialog(QDialog):
    level_changed = pyqtSignal()

    def __init__(self, word_id: int, current: int, parent=None):
        super().__init__(parent)
        self.word_id = word_id
        self.setWindowTitle("Modifier le niveau")
        self.setModal(True)
        self.setMinimumWidth(300)

        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(f"Niveau actuel : {current} – {db.LEVEL_NAMES[current]}"))
        lay.addWidget(h_sep())

        self.combo = QComboBox()
        for lvl, name in db.LEVEL_NAMES.items():
            self.combo.addItem(f"Niveau {lvl} – {name}", lvl)
        self.combo.setCurrentIndex(current)
        lay.addWidget(self.combo)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self._apply)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)

    def _apply(self):
        db.set_word_level(self.word_id, self.combo.currentData())
        self.level_changed.emit()
        self.accept()


# ══════════════════════════════════════════════════════════════════════════════
# ONGLET : STATISTIQUES
# ══════════════════════════════════════════════════════════════════════════════

class BarChart(QWidget):
    """Mini graphique en barres dessiné avec QPainter."""

    def __init__(self, data: list[tuple], colors: list, parent=None):
        super().__init__(parent)
        self.data   = data    # [(label, value), ...]
        self.colors = colors
        self.setMinimumHeight(160)

    def paintEvent(self, event):
        if not self.data:
            return
        p  = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h   = self.width(), self.height()
        pad    = 30
        max_v  = max(v for _, v in self.data) or 1
        bar_w  = (w - 2 * pad) / len(self.data) - 6

        for i, (label, val) in enumerate(self.data):
            x    = pad + i * ((w - 2 * pad) / len(self.data))
            bar_h= (val / max_v) * (h - pad - 40)
            y    = h - pad - bar_h

            col = QColor(self.colors[i % len(self.colors)])
            p.setBrush(QBrush(col))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(int(x), int(y), int(bar_w), int(bar_h), 4, 4)

            # Valeur au-dessus
            p.setPen(QPen(QColor(TEXT)))
            p.setFont(QFont("Arial", 10))
            p.drawText(int(x), int(y) - 4, int(bar_w), 20,
                       Qt.AlignmentFlag.AlignCenter, str(val))

            # Label en bas
            p.setFont(QFont("Arial", 9))
            p.drawText(int(x), h - pad + 2, int(bar_w), pad,
                       Qt.AlignmentFlag.AlignCenter, str(label))

        p.end()


class StatsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        t = QLabel("📊  Statistiques")
        t.setObjectName("title")
        root.addWidget(t)
        root.addWidget(h_sep())

        # Scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        inner = QWidget()
        self.inner_lay = QVBoxLayout(inner)
        self.inner_lay.setSpacing(16)
        scroll.setWidget(inner)
        root.addWidget(scroll)

        self.refresh()

    def refresh(self):
        # Vider l'inner layout
        while self.inner_lay.count():
            item = self.inner_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        stats = db.get_stats()
        total = stats["total"]
        due   = stats["due_today"]
        by_lvl= stats["by_level"]
        by_fam= stats["by_famille"]
        sess  = stats["sessions"]

        # ── KPIs ──────────────────────────────────────────────────────────────
        kpi_row = QHBoxLayout()
        mastered = sum(c for l, c in by_lvl if l == 5)
        in_prog  = sum(c for l, c in by_lvl if 1 <= l <= 4)
        new_     = sum(c for l, c in by_lvl if l == 0)

        for val, label, color in [
            (total,    "Total mots",      ACCENT),
            (due,      "À réviser auj.",  ORANGE),
            (mastered, "Maîtrisés",       GREEN),
            (new_,     "Nouveaux",        "#00bcd4"),
        ]:
            c = card_frame()
            cl = QVBoxLayout(c)
            cl.setSpacing(2)
            v_lbl = QLabel(str(val))
            v_lbl.setStyleSheet(f"font-size:36px; font-weight:bold; color:{color};")
            v_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            n_lbl = QLabel(label)
            n_lbl.setStyleSheet(f"font-size:12px; color:{TEXT_DIM};")
            n_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(v_lbl)
            cl.addWidget(n_lbl)
            kpi_row.addWidget(c)

        kpi_w = QWidget()
        kpi_w.setLayout(kpi_row)
        self.inner_lay.addWidget(kpi_w)

        # ── Barre progression globale ──────────────────────────────────────────
        pct = round(mastered / total * 100) if total else 0
        prog_lbl = QLabel(f"Progression globale  —  {mastered}/{total} mots maîtrisés  ({pct}%)")
        prog_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;")
        prog = QProgressBar()
        prog.setRange(0, total or 1)
        prog.setValue(mastered)
        prog.setFormat(f"  {pct}%")
        prog.setFixedHeight(20)
        self.inner_lay.addWidget(prog_lbl)
        self.inner_lay.addWidget(prog)

        # ── Graphique par niveau ───────────────────────────────────────────────
        lvl_lbl = QLabel("Distribution par niveau SRS")
        lvl_lbl.setStyleSheet("font-size:15px; font-weight:bold;")
        self.inner_lay.addWidget(lvl_lbl)

        lvl_data_full = {l: 0 for l in range(6)}
        for l, c in by_lvl:
            lvl_data_full[l] = c
        chart_lvl = BarChart(
            [(db.LEVEL_NAMES[l], lvl_data_full[l]) for l in range(6)],
            LEVEL_COLORS,
        )
        self.inner_lay.addWidget(chart_lvl)

        # ── Graphique par famille ──────────────────────────────────────────────
        if by_fam:
            fam_lbl = QLabel("Distribution par famille (Top 10)")
            fam_lbl.setStyleSheet("font-size:15px; font-weight:bold;")
            self.inner_lay.addWidget(fam_lbl)

            chart_fam = BarChart(
                [(f, c) for f, c in by_fam],
                [ACCENT, ORANGE, "#ffd700", GREEN, "#00bcd4", "#9c27b0",
                 "#ff5722", "#795548", "#607d8b", ACCENT],
            )
            self.inner_lay.addWidget(chart_fam)

        # ── Sessions récentes ──────────────────────────────────────────────────
        if sess:
            sess_lbl = QLabel("Sessions récentes")
            sess_lbl.setStyleSheet("font-size:15px; font-weight:bold;")
            self.inner_lay.addWidget(sess_lbl)

            tbl = QTableWidget(len(sess), 5)
            tbl.setHorizontalHeaderLabels(["Date", "Mode", "Filtre", "Questions", "Score"])
            tbl.verticalHeader().setVisible(False)
            tbl.horizontalHeader().setStretchLastSection(True)
            tbl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            tbl.setMaximumHeight(200)

            for r, s in enumerate(sess):
                tbl.setRowHeight(r, 36)
                date_str = s.get("date_debut", "")[:16] if s.get("date_debut") else ""
                total_q  = s.get("total_questions", 0)
                total_c  = s.get("total_correct", 0)
                pct_s    = f"{round(total_c/total_q*100)}%" if total_q else "—"

                for col, val in enumerate([
                    date_str, s.get("mode", ""), s.get("filtre", ""),
                    str(total_q), f"{total_c}/{total_q} ({pct_s})"
                ]):
                    tbl.setItem(r, col, QTableWidgetItem(val))

            self.inner_lay.addWidget(tbl)

        self.inner_lay.addStretch()


# ══════════════════════════════════════════════════════════════════════════════
# ONGLET : IMPORTATION
# ══════════════════════════════════════════════════════════════════════════════

class ImportWidget(QWidget):
    imported = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(40, 30, 40, 30)
        root.setSpacing(20)
        root.setAlignment(Qt.AlignmentFlag.AlignTop)

        t = QLabel("📥  Importer des Mots")
        t.setObjectName("title")
        root.addWidget(t)
        root.addWidget(h_sep())

        # Instructions
        info = QLabel(
            "Importez un fichier CSV ou Excel contenant vos mots japonais.\n"
            "L'application détecte automatiquement les colonnes.\n\n"
            "Colonnes reconnues (noms flexibles) :\n"
            "  • kana / hiragana / katakana\n"
            "  • kanji\n"
            "  • romaji\n"
            "  • traduction / translation / français\n"
            "  • famille / type / category\n"
            "  • sens / exemple / note"
        )
        info.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; line-height:1.6;")
        root.addWidget(info)

        root.addWidget(h_sep())

        # Sélection fichier
        file_row = QHBoxLayout()
        self.path_lbl = QLineEdit()
        self.path_lbl.setPlaceholderText("Aucun fichier sélectionné…")
        self.path_lbl.setReadOnly(True)
        file_row.addWidget(self.path_lbl)

        btn_browse = QPushButton("📁  Parcourir…")
        btn_browse.clicked.connect(self._browse)
        file_row.addWidget(btn_browse)
        root.addLayout(file_row)

        # Bouton import
        self.btn_import = QPushButton("⬆  Importer")
        self.btn_import.setEnabled(False)
        self.btn_import.setStyleSheet(f"""
            QPushButton {{
                background-color: {ACCENT}; color: white;
                font-size:16px; font-weight:bold;
                padding:12px 40px; border-radius:9px;
            }}
            QPushButton:hover {{ background-color: #c73550; }}
            QPushButton:disabled {{ background-color: #3a3a5c; color: {TEXT_DIM}; }}
        """)
        self.btn_import.clicked.connect(self._import)
        root.addWidget(self.btn_import, alignment=Qt.AlignmentFlag.AlignLeft)

        # Résultat
        self.result_lbl = QLabel("")
        self.result_lbl.setWordWrap(True)
        self.result_lbl.setStyleSheet("font-size:13px;")
        root.addWidget(self.result_lbl)
        root.addStretch()

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Ouvrir un fichier",
            str(Path.home()),
            "Fichiers supportés (*.csv *.xlsx *.xls);;CSV (*.csv);;Excel (*.xlsx *.xls)"
        )
        if path:
            self.path_lbl.setText(path)
            self.btn_import.setEnabled(True)
            self.result_lbl.setText("")

    def _import(self):
        path = self.path_lbl.text()
        if not path:
            return

        self.btn_import.setEnabled(False)
        self.btn_import.setText("Importation…")

        if path.lower().endswith((".xlsx", ".xls")):
            added, skipped, errors = db.import_from_excel(path)
        else:
            added, skipped, errors = db.import_from_csv(path)

        self.btn_import.setEnabled(True)
        self.btn_import.setText("⬆  Importer")

        if errors:
            self.result_lbl.setText("❌ Erreur :\n" + "\n".join(errors))
            self.result_lbl.setStyleSheet(f"color:{RED}; font-size:13px;")
        else:
            self.result_lbl.setText(
                f"✅  Terminé !\n"
                f"   {added} mot(s) ajouté(s)\n"
                f"   {skipped} ignoré(s) (déjà présents ou incomplets)"
            )
            self.result_lbl.setStyleSheet(f"color:{GREEN}; font-size:13px;")
            if added > 0:
                self.imported.emit()


# ══════════════════════════════════════════════════════════════════════════════
# FENÊTRE PRINCIPALE
# ══════════════════════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎌  Japonais Flashcard")
        self.setMinimumSize(860, 680)
        self.resize(960, 760)
        self._build()

    def _build(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Header
        header = QWidget()
        header.setFixedHeight(54)
        header.setStyleSheet(f"background-color: {BG3};")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(20, 0, 20, 0)
        logo = QLabel("🎌  Japonais Flashcard")
        logo.setStyleSheet("font-size:20px; font-weight:bold; color:#ffffff;")
        hl.addWidget(logo)
        hl.addStretch()
        sub = QLabel("v1.0")
        sub.setStyleSheet(f"color:{TEXT_DIM}; font-size:12px;")
        hl.addWidget(sub)
        root.addWidget(header)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)

        self.quiz_w   = QuizWidget()
        self.cards_w  = CardsWidget()
        self.stats_w  = StatsWidget()
        self.import_w = ImportWidget()
        self.settings_w = SettingsWidget()

        self.tabs.addTab(self.quiz_w,   "  🎯  Quiz  ")
        self.tabs.addTab(self.cards_w,  "  📚  Mes Cartes  ")
        self.tabs.addTab(self.stats_w,  "  📊  Statistiques  ")
        self.tabs.addTab(self.import_w, "  📥  Importer  ")
        self.tabs.addTab(self.settings_w, "  ⚙️  Paramètres  ")

        # Connecter import → refresh des autres onglets
        self.import_w.imported.connect(self._on_import)
        self.tabs.currentChanged.connect(self._on_tab_change)

        root.addWidget(self.tabs)

    def _on_import(self):
        self.quiz_w.refresh()
        self.cards_w.refresh()
        self.stats_w.refresh()

    def _on_tab_change(self, idx: int):
        if idx == 1:
            self.cards_w.refresh()
        elif idx == 2:
            self.stats_w.refresh()
        elif idx == 0:
            self.quiz_w.refresh()

# ══════════════════════════════════════════════════════════════════════════════
# ONGLET : PARAMÈTRES
# ══════════════════════════════════════════════════════════════════════════════

class SettingsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings = QSettings("JapaneseApp", "Flashcards")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(40, 30, 40, 30)
        root.setSpacing(20)
        root.setAlignment(Qt.AlignmentFlag.AlignTop)

        t = QLabel("⚙️  Paramètres")
        t.setObjectName("title")
        root.addWidget(t)
        root.addWidget(h_sep())

        # Carte de paramètres
        card = card_frame()
        cl = QFormLayout(card)
        cl.setContentsMargins(30, 30, 30, 30)
        cl.setSpacing(15)

        # Combo box pour le mode d'affichage Reverse
        self.rev_display_cb = QComboBox()
        self.rev_display_cb.addItems(["Kana uniquement", "Romaji uniquement", "Kana + Romaji"])
        
        # Charger la valeur sauvegardée (0 par défaut)
        saved_idx = self.settings.value("reverse_display", 0, type=int)
        self.rev_display_cb.setCurrentIndex(saved_idx)
        
        # Sauvegarder automatiquement au changement
        self.rev_display_cb.currentIndexChanged.connect(self._save_settings)

        lbl = QLabel("Affichage des réponses (Mode FR → JP) :")
        lbl.setStyleSheet(f"color:{TEXT_DIM};")
        cl.addRow(lbl, self.rev_display_cb)

        root.addWidget(card)
        root.addStretch()

    def _save_settings(self, idx):
        self.settings.setValue("reverse_display", idx)


# ══════════════════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE
# ══════════════════════════════════════════════════════════════════════════════

def main():
    from pathlib import Path

    db.init_db()

    app = QApplication(sys.argv)
    app.setApplicationName("Japonais Flashcard")
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)

    # Police avec support japonais
    for fam in ["Noto Sans JP", "Yu Gothic", "Meiryo", "MS Gothic"]:
        f = QFont(fam)
        if f.exactMatch():
            app.setFont(f)
            break

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
