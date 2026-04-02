"""
main.py — Japonais Flashcard V2
Stack : Python 3.10+ | PyQt6 | SQLite | pygame
"""
import os, sys, io, struct, math, json, random
from pathlib import Path
from datetime import datetime, timedelta
from urllib import request as urllib_request

from PyQt6.QtCore  import (Qt, QThread, pyqtSignal, QTimer,
                            QPropertyAnimation, QEasingCurve, QSettings,
                            QPoint, QRect)
from PyQt6.QtGui   import (QColor, QFont, QPainter, QPen, QBrush,
                            QLinearGradient, QIcon, QPixmap)
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QFormLayout, QLabel, QPushButton, QComboBox, QSpinBox,
    QLineEdit, QCheckBox, QTextEdit, QTableWidget, QTableWidgetItem,
    QTabWidget, QProgressBar, QFileDialog, QMessageBox, QStackedWidget,
    QFrame, QScrollArea, QHeaderView, QSizePolicy, QAbstractItemView,
    QDialog, QDialogButtonBox, QSlider, QGroupBox, QGraphicsOpacityEffect,
)

import database as db
import kana_data as kd

# ══════════════════════════════════════════════════════════════════════════════
# PALETTE & STYLES
# ══════════════════════════════════════════════════════════════════════════════
BG       = "#0d0d1a"
BG2      = "#13132b"
BG3      = "#1a1a3e"
BG4      = "#0f2a4a"
ACCENT   = "#e94560"
ACCENT2  = "#00b4d8"
TEXT     = "#e8e8f0"
TEXT_DIM = "#6c6c8a"
GREEN    = "#43c96e"
RED      = "#f44336"
ORANGE   = "#ff9800"
GOLD     = "#ffd700"

LEVEL_COLORS = ["#e94560","#ff6b35","#ffd700","#9ccc65","#43c96e","#00b4d8"]

APP_STYLE = f"""
QMainWindow, QDialog {{ background:{BG}; color:{TEXT}; }}
QWidget {{ background:{BG}; color:{TEXT};
    font-family:'Segoe UI','Noto Sans JP',Arial; font-size:14px; }}

/* ── Fix critique : labels transparents (évite les fonds noirs dans les grids) */
QLabel {{ background:transparent; }}

/* ── Sous-onglets internes (Stats, SessionDetail…) */
QTabWidget::pane {{
    border:1px solid #252540; border-radius:8px;
    background:{BG2}; margin-top:0px;
}}
QTabBar {{ background:transparent; }}
QTabBar::tab {{
    background:{BG}; color:{TEXT_DIM};
    padding:9px 18px; border-radius:6px 6px 0 0;
    margin-right:2px; font-size:13px;
    border:1px solid #252540; border-bottom:none;
}}
QTabBar::tab:selected {{
    background:{BG2}; color:{ACCENT}; font-weight:bold;
    border-bottom:2px solid {ACCENT};
}}
QTabBar::tab:hover:!selected {{ color:{TEXT}; background:#1a1a30; }}

QPushButton {{
    background:{BG3}; color:{TEXT}; border:none;
    padding:9px 18px; border-radius:8px; font-size:14px;
}}
QPushButton:hover {{ background:{BG4}; }}
QPushButton:pressed {{ background:{ACCENT}; color:#fff; }}
QPushButton:disabled {{ background:#15152a; color:{TEXT_DIM}; }}

QLineEdit, QComboBox, QSpinBox, QTextEdit {{
    background:{BG2}; border:1px solid #252540;
    border-radius:8px; padding:8px 10px; color:{TEXT}; font-size:14px;
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {{ border-color:{ACCENT2}; }}
QComboBox::drop-down {{ border:none; width:26px; background:transparent; }}
QComboBox::down-arrow {{ border:none; }}
QComboBox QAbstractItemView {{
    background:{BG2}; border:1px solid #252540;
    selection-background-color:{BG3}; color:{TEXT}; outline:0;
}}

QTableWidget {{
    background:{BG2}; border:1px solid #252540; border-radius:8px;
    gridline-color:#1a1a38; selection-background-color:{BG3};
    alternate-background-color:#0f0f22;
}}
QTableWidget::item {{ padding:7px; background:transparent; }}
QHeaderView::section {{
    background:{BG3}; color:{TEXT}; padding:9px;
    border:none; font-weight:bold; font-size:13px;
}}
QScrollBar:vertical {{ background:{BG2}; width:7px; border-radius:4px; margin:0; }}
QScrollBar::handle:vertical {{ background:#2a2a4a; border-radius:4px; min-height:24px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
QScrollBar:horizontal {{ background:{BG2}; height:7px; border-radius:4px; }}
QScrollBar::handle:horizontal {{ background:#2a2a4a; border-radius:4px; }}
QProgressBar {{
    background:{BG2}; border:1px solid #252540; border-radius:6px;
    text-align:center; color:{TEXT}; font-size:12px;
}}
QProgressBar::chunk {{
    background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {ACCENT},stop:1 {ACCENT2});
    border-radius:6px;
}}
QSlider::groove:horizontal {{ height:6px; background:#252540; border-radius:3px; }}
QSlider::handle:horizontal {{
    background:{ACCENT}; border:none; width:16px; height:16px;
    margin:-5px 0; border-radius:8px;
}}
QSlider::sub-page:horizontal {{ background:{ACCENT}; border-radius:3px; }}
QCheckBox {{ spacing:8px; background:transparent; }}
QCheckBox::indicator {{
    width:18px; height:18px; border-radius:5px;
    border:2px solid #2a2a4a; background:{BG2};
}}
QCheckBox::indicator:checked {{ background:{ACCENT}; border-color:{ACCENT}; }}

/* ── GroupBox : titre avec fond explicitement transparent */
QGroupBox {{
    border:1px solid #252540; border-radius:10px;
    margin-top:14px; padding-top:8px;
    font-weight:bold;
}}
QGroupBox::title {{
    subcontrol-origin:margin; left:14px; top:0px;
    padding:0 8px; color:{ACCENT2};
    background:{BG};
}}

/* ── Cartes ── */
QFrame#card {{
    background:{BG2}; border-radius:16px; border:1px solid #252540;
}}
QFrame#card_glow {{
    background:{BG2}; border-radius:16px; border:1px solid {ACCENT};
}}
QFrame#separator {{ background:#252540; max-height:1px; }}

/* ── Labels nommés ── */
QLabel#title  {{ font-size:22px; font-weight:bold; color:{ACCENT}; background:transparent; }}
QLabel#kana   {{ font-size:62px; font-weight:bold; color:{TEXT}; background:transparent; }}
QLabel#kanji  {{ font-size:28px; color:#a0a0c8; background:transparent; }}
QLabel#romaji {{ font-size:20px; color:{TEXT_DIM}; font-style:italic; background:transparent; }}
QLabel#badge_new  {{ background:#e9456033; color:{ACCENT}; border:1px solid {ACCENT};
    border-radius:10px; padding:3px 10px; font-size:12px; font-weight:bold; }}
QLabel#badge_ok   {{ background:#43c96e33; color:{GREEN}; border:1px solid {GREEN};
    border-radius:10px; padding:3px 10px; font-size:12px; font-weight:bold; }}
QLabel#badge_cyan {{ background:#00b4d833; color:{ACCENT2}; border:1px solid {ACCENT2};
    border-radius:10px; padding:3px 10px; font-size:12px; font-weight:bold; }}

/* ── Sidebar nav ── */
QWidget#sidebar {{
    background:{BG2};
    border-right:1px solid #1e1e38;
}}
QPushButton#nav_btn {{
    background:transparent; color:{TEXT_DIM}; border:none;
    border-radius:10px; font-size:22px;
    padding:6px;
}}
QPushButton#nav_btn:hover {{
    background:#252540; color:{TEXT};
}}
QPushButton#nav_btn[active=true] {{
    background:{ACCENT}1a; color:{ACCENT};
}}
"""

BTN_ANS = f"""
    QPushButton {{
        background:{BG2}; color:{TEXT}; border:2px solid #2a2a4a;
        border-radius:12px; padding:14px 16px; font-size:18px; text-align:left;
    }}
    QPushButton:hover {{ border-color:{ACCENT2}; background:#161632; }}
    QPushButton:disabled {{ background:{BG2}; color:{TEXT}; }}
"""
BTN_ANS_OK = f"""
    QPushButton {{
        background:#0d3320; border:2px solid {GREEN};
        border-radius:12px; padding:14px 16px; font-size:18px; text-align:left; color:#81c784;
    }}
"""
BTN_ANS_FAIL = f"""
    QPushButton {{
        background:#3a0d0d; border:2px solid {RED};
        border-radius:12px; padding:14px 16px; font-size:18px; text-align:left; color:#ef9a9a;
    }}
"""
BTN_KANA_UNSEL = f"""
    QPushButton {{
        background:{BG2}; color:{TEXT}; border:1px solid #252540;
        border-radius:7px; padding:4px; font-size:18px;
        min-width:40px; min-height:40px; max-width:40px; max-height:40px;
    }}
    QPushButton:hover {{ border-color:{ACCENT2}; background:#1a2a40; }}
"""
BTN_KANA_SEL = f"""
    QPushButton {{
        background:{ACCENT2}1a; color:{ACCENT2}; border:2px solid {ACCENT2};
        border-radius:7px; padding:4px; font-size:18px;
        min-width:40px; min-height:40px; max-width:40px; max-height:40px;
        font-weight:bold;
    }}
"""

# ══════════════════════════════════════════════════════════════════════════════
# HELPERS UI
# ══════════════════════════════════════════════════════════════════════════════

def h_sep():
    f = QFrame(); f.setObjectName("separator")
    f.setFrameShape(QFrame.Shape.HLine); return f

def card_frame(glow=False):
    f = QFrame()
    f.setObjectName("card_glow" if glow else "card")
    return f

def badge(text, obj_name="badge_new"):
    l = QLabel(text); l.setObjectName(obj_name); return l

def accent_btn(text: str, color: str = ACCENT) -> QPushButton:
    b = QPushButton(text)
    b.setStyleSheet(f"""
        QPushButton {{
            background:{color}; color:#fff; font-size:15px; font-weight:bold;
            padding:11px 32px; border-radius:9px; border:none;
        }}
        QPushButton:hover {{ background:{color}cc; }}
        QPushButton:disabled {{ background:#252540; color:{TEXT_DIM}; }}
    """)
    return b


# ══════════════════════════════════════════════════════════════════════════════
# ANIMATION UTILITIES
# ══════════════════════════════════════════════════════════════════════════════

class FadeAnim:
    """Fade opacity animation. Keeps effect/anim alive as long as this object lives."""
    def __init__(self, widget, duration=200, start=0.0, end=1.0, callback=None):
        self._effect = QGraphicsOpacityEffect(widget)
        widget.setGraphicsEffect(self._effect)
        self._anim = QPropertyAnimation(self._effect, b"opacity")
        self._anim.setDuration(duration)
        self._anim.setStartValue(start)
        self._anim.setEndValue(end)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        if callback:
            self._anim.finished.connect(callback)
        self._anim.finished.connect(lambda: widget.setGraphicsEffect(None))
        self._anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR NAVIGATION (remplace QTabWidget)
# ══════════════════════════════════════════════════════════════════════════════

_NAV_ITEMS = [
    ("🎯", "QUIZ"),
    ("🔤", "KANA"),
    ("🈯", "KANJI"),
    ("📚", "CARDS"),
    ("📊", "STATS"),
    ("📥", "IMPORT"),
    ("⚙️", "SETTINGS"),
]

class SideBar(QWidget):
    page_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(120) 
        self._btns: list[QPushButton] = []
        self._current = -1
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 12)
        lay.setSpacing(0)

        # ── Logo ──────────────────────────────────────────────────────────────
        logo_w = QWidget()
        logo_w.setFixedHeight(110) 
        logo_w.setStyleSheet(f"background:transparent;")
        ll = QVBoxLayout(logo_w); ll.setContentsMargins(0,15,0,10)

        logo_path = Path(__file__).parent / "img assets" / "GakuLogo.png"
        logo_lbl  = QLabel()
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if logo_path.exists():
            pix = QPixmap(str(logo_path)).scaled(
                100, 100, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            logo_lbl.setPixmap(pix)
        else:
            logo_lbl.setText("学")
            logo_lbl.setStyleSheet(f"font-size:72px; color:{ACCENT}; font-weight:bold;")
        ll.addWidget(logo_lbl)
        
        lay.addWidget(logo_w)

        # ── Separator ─────────────────────────────────────────────────────────
        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        # Correction du margin à 20px (au lieu de 180px) pour qu'il soit visible
        sep.setStyleSheet("background:#1e1e38; max-height:1px; margin:0 20px;")
        lay.addSpacing(40)
        lay.addWidget(sep)
        
        # Espace supplémentaire juste après le logo
        lay.addSpacing(20) 

        # ── Nav buttons ───────────────────────────────────────────────────────
        for i, (icon, label) in enumerate(_NAV_ITEMS):
            
            # 1. Le bouton devient le conteneur global !
            btn = QPushButton()
            btn.setObjectName("nav_btn")
            btn.setFixedHeight(85) # La hauteur de la zone cliquable
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setToolTip(label)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, idx=i: self.select(idx))
            
            # 2. On met un Layout DANS le bouton
            il = QVBoxLayout(btn)
            il.setContentsMargins(0, 10, 0, 10)
            il.setSpacing(2)

            # 3. Icône (WA_TransparentForMouseEvents évite qu'elle bloque le clic du bouton en dessous)
            icon_lbl = QLabel(icon)
            icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            il.addWidget(icon_lbl)

            # 4. Texte (Idem, on le rend "transparent" à la souris)
            txt_lbl = QLabel(label)
            txt_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            txt_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            il.addWidget(txt_lbl)

            self._btns.append(btn)
            lay.addWidget(btn)
            
            # 5. Espacement beaucoup plus prononcé entre chaque onglet
            lay.addSpacing(15) 

        lay.addStretch()

        # ── Version ───────────────────────────────────────────────────────────
        ver = QLabel("V2")
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ver.setStyleSheet(f"font-size:11px; color:#2a2a4a; background:transparent;")
        lay.addWidget(ver)

    def select(self, idx: int):
        if idx == self._current:
            return
        for i, btn in enumerate(self._btns):
            active = (i == idx)
            btn.setChecked(active)
            
            # On récupère les deux Textes (Labels) qui sont à l'intérieur du layout du bouton
            icon_lbl = btn.layout().itemAt(0).widget()
            txt_lbl  = btn.layout().itemAt(1).widget()
            
            if active:
                # Style du conteneur (Bouton)
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background:{TEXT_DIM}90; border:none; border-radius:16px;
                    }}
                """)
                # Style du texte à l'intérieur
                icon_lbl.setStyleSheet(f"font-size:40px; color:{ACCENT}; background:transparent;")
                txt_lbl.setStyleSheet(f"font-size:15px; font-weight:bold; color:{ACCENT}; background:transparent;")
            else:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background:transparent; border:none; border-radius:16px;
                    }}
                    QPushButton:hover {{ background:#252540; }}
                """)
                icon_lbl.setStyleSheet(f"font-size:36px; color:{TEXT_DIM}; background:transparent;")
                txt_lbl.setStyleSheet(f"font-size:14px; color:{TEXT}; font-weight:bold; background:transparent;")
                
        self._current = idx
        self.page_changed.emit(idx)


# ══════════════════════════════════════════════════════════════════════════════
# SFX (Sons via fichiers audio)
# ══════════════════════════════════════════════════════════════════════════════
from pathlib import Path

_sfx_cache: dict[str, object] = {}
_pygame_ok = False

def _init_pygame():
    global _pygame_ok
    if _pygame_ok:
        return True
    try:
        import pygame
        if not pygame.mixer.get_init():
            pygame.mixer.pre_init(44100, -16, 2, 512)
            pygame.mixer.init()
        _pygame_ok = True
        return True
    except Exception:
        return False

def play_sfx(name: str, volume: float = 0.7):
    """Joue un son SFX par son nom ('correct', 'wrong', 'tick')."""
    if not _init_pygame():
        return
    
    try:
        import pygame
        # Si le son n'a pas encore été chargé, on le cherche dans le dossier 'assets'
        if name not in _sfx_cache:
            assets_dir = Path(__file__).parent / "sound assets"
            
            # Tu peux utiliser .wav ou .mp3 ici selon ce que tu as téléchargé
            file_path = assets_dir / f"{name}.wav" 
            
            if file_path.exists():
                _sfx_cache[name] = pygame.mixer.Sound(str(file_path))
            else:
                print(f"Attention : Fichier audio manquant -> {file_path}")
                _sfx_cache[name] = None  # On mémorise qu'il manque pour ne pas spammer d'erreurs
                return
                
        # On joue le son s'il a bien été trouvé
        snd = _sfx_cache[name]
        if snd:
            snd.set_volume(min(1.0, volume))
            snd.play()
    except Exception as e:
        print(f"Erreur lors de la lecture du son {name} : {e}")


# ══════════════════════════════════════════════════════════════════════════════
# TTS THREAD
# ══════════════════════════════════════════════════════════════════════════════

class TTSThread(QThread):
    error_signal = pyqtSignal(str)

    def __init__(self, text: str, volume: float = 1.0, parent=None):
        super().__init__(parent)
        self.text   = text
        self.volume = volume

    def run(self):
        try:
            from gtts import gTTS
            import tempfile, time
            import pygame

            tts = gTTS(text=self.text, lang="ja")
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
                fname = f.name
            tts.save(fname)

            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.music.load(fname)
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.05)
            pygame.mixer.music.unload()
            try: os.unlink(fname)
            except Exception: pass
            return
        except Exception:
            pass

        try:
            import pyttsx3
            engine = pyttsx3.init()
            for v in engine.getProperty("voices"):
                if "japanese" in v.name.lower() or "ja" in v.id.lower():
                    engine.setProperty("voice", v.id); break
            engine.setProperty("volume", self.volume)
            engine.say(self.text)
            engine.runAndWait()
        except Exception as e:
            self.error_signal.emit("TTS indisponible (installez gTTS + pygame).")


def _get_settings() -> QSettings:
    return QSettings("JapaneseApp", "Flashcards")

def sfx_vol() -> float:
    return _get_settings().value("sfx_volume", 70, type=int) / 100

def tts_vol() -> float:
    return _get_settings().value("tts_volume", 80, type=int) / 100

def sfx_enabled() -> bool:
    return bool(_get_settings().value("sfx_enabled", True, type=bool))

def auto_tts() -> bool:
    return bool(_get_settings().value("auto_tts", False, type=bool))

def timer_enabled() -> bool:
    return bool(_get_settings().value("timer_enabled", False, type=bool))

def timer_secs() -> int:
    return _get_settings().value("timer_seconds", 10, type=int)


# ══════════════════════════════════════════════════════════════════════════════
# QUIZ : CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

class QuizConfigWidget(QWidget):
    start_quiz = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.setSpacing(22); root.setContentsMargins(40,40,40,40)

        t = QLabel("🎯  Nouvelle Session de Quiz")
        t.setObjectName("title"); t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # On force une police plus grande pour le titre (28px)
        t.setStyleSheet(f"font-size:28px; font-weight:bold; color:{ACCENT}; background:transparent;")
        root.addWidget(t); root.addWidget(h_sep())

        card = card_frame()
        # On augmente un peu l'espacement de la grille (18 au lieu de 14) pour laisser respirer le gros texte
        cl   = QGridLayout(card); cl.setSpacing(18); cl.setContentsMargins(40,40,40,40)

        def row(label, widget, r):
            lb = QLabel(label)
            # Labels plus gros et en gras (16px)
            lb.setStyleSheet(f"color:{TEXT_DIM}; font-size:16px; font-weight:bold;")
            # Menus déroulants et champs plus gros (16px) avec plus de padding
            widget.setStyleSheet("font-size:16px; padding:10px;")
            cl.addWidget(lb, r, 0); cl.addWidget(widget, r, 1)

        self.famille_cb = QComboBox(); self.famille_cb.setMinimumWidth(260) # Légèrement élargi
        self.mode_cb    = QComboBox()
        self.mode_cb.addItems(["🧠 Smart SRS","🎲 Aléatoire","💀 Mort Subite"])
        self.size_sp    = QSpinBox()
        self.size_sp.setRange(5,500); self.size_sp.setValue(20); self.size_sp.setSingleStep(5)
        self.dir_cb     = QComboBox()
        self.dir_cb.addItems(["🇯🇵 → 🇫🇷  Japonais → Français",
                               "🇫🇷 → 🇯🇵  Français → Japonais", 
                               "🔀  Aléatoire (Mixte)"])
        self.input_cb   = QComboBox()
        self.input_cb.addItems(["✅  QCM (4 choix)","✏️  Écriture libre"])
        
        self.focus_chk  = QCheckBox("Réviser uniquement les mots ⭐ Focus")
        # Case à cocher plus grande (16px)
        self.focus_chk.setStyleSheet("font-size:16px; font-weight:bold;")

        row("Famille / Type :", self.famille_cb, 0)
        row("Mode :",            self.mode_cb,   1)
        row("Nombre de mots :",  self.size_sp,   2)
        row("Direction :",       self.dir_cb,    3)
        row("Saisie :",          self.input_cb,  4)
        cl.addWidget(self.focus_chk, 5, 0, 1, 2)
        root.addWidget(card)
        
        # Bouton Démarrer personnalisé beaucoup plus gros (20px)
        btn = QPushButton("▶   Démarrer")
        btn.setFixedHeight(54)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background:{ACCENT}; color:#fff; font-size:20px; font-weight:bold;
                padding:10px 40px; border-radius:12px; border:none;
            }}
            QPushButton:hover {{ background:{ACCENT}cc; }}
        """)
        btn.clicked.connect(self._emit)
        root.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.info_lbl = QLabel("")
        # Texte d'information de la base de données agrandi (15px)
        self.info_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:15px;")
        self.info_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.info_lbl)
        
        self._update_info()
        self.refresh_familles()

    def refresh_familles(self):
        self.famille_cb.clear()
        self.famille_cb.addItem("✨ Tous les mots")
        for f in db.get_familles():
            self.famille_cb.addItem(f)
        self._update_info()

    def _update_info(self):
        total = db.count_words()
        due   = db.get_stats().get("due_today", 0)
        self.info_lbl.setText(f"{total} mots en base  •  {due} cartes à réviser aujourd'hui")

    def _emit(self):
        t       = self.famille_cb.currentText()
        famille = None if t.startswith("✨") else t
        modes   = {0:"smart", 1:"random", 2:"infini"}
        self.start_quiz.emit({
            "famille":    famille,
            "mode":       modes[self.mode_cb.currentIndex()],
            "size":       self.size_sp.value(),
            "dir_mode":   self.dir_cb.currentIndex(),
            "write_mode": self.input_cb.currentIndex() == 1,
            "focus_only": self.focus_chk.isChecked(),
        })


# ══════════════════════════════════════════════════════════════════════════════
# QUIZ : SESSION
# ══════════════════════════════════════════════════════════════════════════════

class QuizSessionWidget(QWidget):
    session_ended = pyqtSignal(dict)

    def __init__(self, config: dict, resume_state: dict = None, parent=None):
        super().__init__(parent)
        self.config     = config
        self.resume_state = resume_state
        self.words      = []
        self.cur        = 0
        self.correct    = 0
        self.answered   = False
        self.session_id = None
        self.is_infini  = config["mode"] == "infini"
        self.write_mode = config.get("write_mode", False)
        self._tts_thread= None
        self._timer     = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer_val = 0
        self._build()
        self._load_words()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build(self):
        root = QVBoxLayout(self)
        root.setSpacing(10); root.setContentsMargins(20,14,20,14)

        # ── Top bar ───────────────────────────────────────────────────────────
        top = QHBoxLayout()
        # --- NOUVEAU BOUTON PAUSE ---
        self.btn_pause = QPushButton("⏸️ Pause")
        self.btn_pause.setFixedWidth(100)
        self.btn_pause.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pause.setStyleSheet(f"""
            QPushButton {{ background: transparent; color: {ORANGE}; border: 2px solid #332a0d; border-radius: 8px; font-weight: bold; }}
            QPushButton:hover {{ background: {ORANGE}; color: #fff; border: 2px solid {ORANGE}; }}
        """)
        self.btn_pause.clicked.connect(self._pause)
        top.addWidget(self.btn_pause)
        # -----------------------------
        self.btn_quit = QPushButton("✕ Quitter")
        self.btn_quit.setFixedWidth(110)
        self.btn_quit.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_quit.setStyleSheet(f"""
            QPushButton {{
                background: transparent; color: {ACCENT};
                border: 2px solid #3a0d0d; border-radius: 8px; font-weight: bold;
            }}
            QPushButton:hover {{
                background: {ACCENT}; color: #fff; border: 2px solid {ACCENT};
            }}
        """)
        self.btn_quit.clicked.connect(self._end)
        top.addWidget(self.btn_quit)

        self.progress = QProgressBar(); self.progress.setFixedHeight(18)
        top.addWidget(self.progress)

        self.score_lbl = QLabel("✓ 0  ✗ 0")
        self.score_lbl.setStyleSheet("font-size:15px; font-weight:bold;")
        self.score_lbl.setFixedWidth(130)
        self.score_lbl.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)
        top.addWidget(self.score_lbl)
        root.addLayout(top)

        # ── Timer bar ─────────────────────────────────────────────────────────
        self.timer_bar = QProgressBar()
        self.timer_bar.setFixedHeight(8)
        self.timer_bar.setTextVisible(False)
        self.timer_bar.setStyleSheet(
            f"QProgressBar::chunk {{ background:{ORANGE}; border-radius:4px; }}"
        )
        self.timer_bar.setVisible(False)
        root.addWidget(self.timer_bar)

        # ── Carte ─────────────────────────────────────────────────────────────
        self.card = card_frame(); self.card.setMinimumHeight(200)
        cl = QVBoxLayout(self.card)
        cl.setAlignment(Qt.AlignmentFlag.AlignCenter); cl.setSpacing(6)

        self.famille_lbl = QLabel("")
        self.famille_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.famille_lbl.setStyleSheet(
            f"font-size:11px; color:{ACCENT}; font-weight:bold; letter-spacing:2px;"
        )
        cl.addWidget(self.famille_lbl)

        self.main_lbl = QLabel(""); self.main_lbl.setObjectName("kana")
        self.main_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_lbl.setWordWrap(True)
        self.main_lbl.setMinimumSize(400, 150) 
        cl.addWidget(self.main_lbl)

        self.second_lbl = QLabel(""); self.second_lbl.setObjectName("kanji")
        self.second_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.addWidget(self.second_lbl)

        self.third_lbl = QLabel(""); self.third_lbl.setObjectName("romaji")
        self.third_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.addWidget(self.third_lbl)

        tts_row = QHBoxLayout()
        self.btn_tts = QPushButton("🔊")
        self.btn_tts.setFixedSize(54,54)
        self.btn_tts.setStyleSheet(
            f"font-size:28px; background:{BG3}; border:1px solid #2a2a4a; border-radius:12px;"
        )
        self.btn_tts.setToolTip("Écouter (gTTS)")
        self.btn_tts.clicked.connect(self._play_tts)
        tts_row.addWidget(self.btn_tts, alignment=Qt.AlignmentFlag.AlignCenter)
        cl.addLayout(tts_row)
        root.addWidget(self.card)

        # ── Zone réponses (QCM) ───────────────────────────────────────────────
        self.ans_widget = QWidget()
        ans_grid = QGridLayout(self.ans_widget); ans_grid.setSpacing(10)
        self.ans_btns   = []
        self.correct_idx= -1
        for i in range(4):
            b = QPushButton(); b.setMinimumHeight(64)
            b.setStyleSheet(BTN_ANS)
            b.clicked.connect(lambda _, idx=i: self._answer(idx))
            ans_grid.addWidget(b, i//2, i%2)
            self.ans_btns.append(b)
        root.addWidget(self.ans_widget)

        # ── Zone réponse écriture ─────────────────────────────────────────────
        self.write_widget = QWidget()
        wl = QVBoxLayout(self.write_widget); wl.setSpacing(8)
        self.write_input = QLineEdit()
        self.write_input.setPlaceholderText("Tapez votre réponse en romaji…")
        self.write_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.write_input.setStyleSheet(
            f"font-size:22px; padding:14px; border:2px solid #2a2a4a; border-radius:10px;"
        )
        self.write_input.returnPressed.connect(self._submit_write)
        wl.addWidget(self.write_input)
        self.btn_submit = accent_btn("✓  Valider", ACCENT2)
        self.btn_submit.clicked.connect(self._submit_write)
        wl.addWidget(self.btn_submit, alignment=Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.write_widget)

        # ── Feedback ──────────────────────────────────────────────────────────
        self.feedback = QLabel("")
        self.feedback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.feedback.setWordWrap(True)
        self.feedback.setStyleSheet("font-size:14px;")
        self.feedback.setFixedHeight(30)
        root.addWidget(self.feedback)

        self.btn_next = QPushButton("Suivant  →")
        self.btn_next.setStyleSheet(
            f"background:{BG4}; font-size:15px; font-weight:bold; padding:10px 40px; border-radius:9px;"
        )
        
        sp = self.btn_next.sizePolicy()
        sp.setRetainSizeWhenHidden(True)
        self.btn_next.setSizePolicy(sp)
        
        self.btn_next.setVisible(False)
        self.btn_next.clicked.connect(self._next)
        root.addWidget(self.btn_next, alignment=Qt.AlignmentFlag.AlignCenter)

    # ── Logique ───────────────────────────────────────────────────────────────

    def _load_words(self):
        if self.resume_state:
            # Si on reprend une session en pause
            self.words = self.resume_state["words"]
            self.cur = self.resume_state["cur"]
            self.correct = self.resume_state["correct"]
            self.session_id = self.resume_state["session_id"]
            if timer_enabled():
                self._timer_val = self.resume_state.get("timer_val", timer_secs() * 10)
                self._resumed_timer = True # Drapeau pour ne pas réinitialiser le timer
            self._update_progress()
            self._show_q()
        else:
            # Nouvelle session (ton code actuel)
            cfg   = self.config
            limit = 500 if self.is_infini else cfg["size"]
            self.words = list(db.get_words_for_session(
                cfg["famille"], limit, cfg["mode"], cfg.get("focus_only", False)
            ))
            random.shuffle(self.words)
            if not self.words:
                QMessageBox.warning(self, "Aucun mot", "Aucun mot disponible pour ces paramètres.")
                self.session_ended.emit({"total":0,"correct":0,"pct":0, "paused": False})
                return
            # On passe maintenant 'cfg' à create_session pour pouvoir Réessayer plus tard !
            self.session_id = db.create_session(cfg["mode"], cfg.get("famille") or "all", cfg)
            self._update_progress()
            self._show_q()

    def _show_q(self):
        if self.cur >= len(self.words):
            if self.is_infini:
                random.shuffle(self.words); self.cur = 0
            else:
                self._end(); return

        self.answered = False
        word = self.words[self.cur]
        dir_mode = self.config.get("dir_mode", 0)
        if dir_mode == 2: # Mode Aléatoire
            self.current_rev = random.choice([True, False])
        else:
            self.current_rev = (dir_mode == 1)
        
        rev = self.current_rev # On utilise notre nouvelle variable

        self.famille_lbl.setText((word["famille"] or "").upper())

        if not rev:
            self.main_lbl.setStyleSheet("font-size:62px; font-weight:bold; color:#fff;")
            self.main_lbl.setText(word["kana"] or "")
            self.second_lbl.setText(word["kanji"] or "")
            self.third_lbl.setText(word["romaji"] or "")
            self.second_lbl.setVisible(True); self.third_lbl.setVisible(True)
            self.btn_tts.setVisible(True); self.btn_tts.setEnabled(True)
            correct_txt = word["traduction"]
        else:
            self.main_lbl.setStyleSheet("font-size:36px; font-weight:bold; color:#fff;")
            self.main_lbl.setText(word["traduction"] or "")
            self.second_lbl.setVisible(False); self.third_lbl.setVisible(False)
            self.btn_tts.setVisible(False)
            s = _get_settings()
            dm = s.value("reverse_display", 0, type=int)
            def fmt(w):
                if dm == 0: return w["kana"]
                elif dm == 1: return w["romaji"]
                return f"{w['kana']} ({w['romaji']})"
            correct_txt = fmt(word)

        # Affichage mode écriture vs QCM
        self.ans_widget.setVisible(not self.write_mode)
        self.write_widget.setVisible(self.write_mode)

        if not self.write_mode:
            dist = db.get_distractors(word, 3)
            if not rev:
                wrongs = [d["traduction"] for d in dist]
            else:
                s  = _get_settings(); dm = s.value("reverse_display", 0, type=int)
                def fmt2(w):
                    if dm==0: return w["kana"]
                    elif dm==1: return w["romaji"]
                    return f"{w['kana']} ({w['romaji']})"
                wrongs = [fmt2(d) for d in dist]
            choices = [correct_txt] + wrongs[:3]
            while len(choices) < 4: choices.append("—")
            random.shuffle(choices)
            self.correct_idx = choices.index(correct_txt)
            for btn, ans in zip(self.ans_btns, choices):
                btn.setText(ans); btn.setEnabled(True)
                btn.setStyleSheet(BTN_ANS)
        else:
            self.write_input.clear(); self.write_input.setEnabled(True)
            self.btn_submit.setEnabled(True)
            QTimer.singleShot(100, self.write_input.setFocus)

        self.feedback.setText(""); self.btn_next.setVisible(False)

        # Timer
        use_timer = timer_enabled()
        self.timer_bar.setVisible(use_timer)
        if use_timer:
            if not hasattr(self, '_resumed_timer') or not self._resumed_timer:
                self._timer_val = timer_secs() * 10
            else:
                self._resumed_timer = False # On éteint le drapeau

            self.timer_bar.setRange(0, timer_secs() * 10)
            self.timer_bar.setRange(0, self._timer_val)
            self.timer_bar.setValue(self._timer_val)
            self._timer.start(100)

        # Animation fade-in carte
        self._animate_card_in()

    def _submit_write(self):
        if self.answered: return
        typed = self.write_input.text().strip()
        if not typed: return
        word      = self.words[self.cur]
        rev = self.current_rev
        correct_t = word["traduction"] if not rev else word["kana"]
        ok = kd.check_romaji(typed, correct_t) if not rev else (
             typed.lower() == correct_t.lower())
        self._process_answer(ok, word)

    def _answer(self, idx: int):
        if self.answered: return
        word = self.words[self.cur]
        ok   = (idx == self.correct_idx)
        for i, btn in enumerate(self.ans_btns):
            btn.setEnabled(False)
            if i == self.correct_idx:     btn.setStyleSheet(BTN_ANS_OK)
            elif i == idx and not ok:     btn.setStyleSheet(BTN_ANS_FAIL)
        self._process_answer(ok, word)

    def _process_answer(self, ok: bool, word):
        self._timer.stop()
        self.answered = True
        if ok: self.correct += 1

        # SFX + Flash carte
        if sfx_enabled():
            play_sfx("correct" if ok else "wrong", sfx_vol())
        self._flash_card(ok)

        db.update_word_after_answer(word["id"], ok)
        if self.session_id:
            db.add_session_detail(self.session_id, word["id"], ok)

        # Révélation carte en mode inverse
        rev = self.current_rev
        

        old = word["niveau_maitrise"]
        new = min(old+1,5) if ok else max(old-1,0)
        if ok:
            self.feedback.setText(f"✅  Correct !   {old} → {new}")
            self.feedback.setStyleSheet(f"font-size:13px; color:{GREEN};")
        else:
            ans = word["traduction"] if not rev else word["kana"]
            self.feedback.setText(f"❌  Faux.  «{ans}»   {old} → {new}")
            self.feedback.setStyleSheet(f"font-size:13px; color:{RED};")

        # Auto-TTS
        if auto_tts():
            expected_cur = self.cur
            delay = 1000 if ok else 1150
            QTimer.singleShot(delay, lambda: self._play_tts_safe(expected_cur))

        self._update_progress()
        if self.is_infini and not ok:
            QTimer.singleShot(2200, self._end); return
        self.btn_next.setVisible(True)

    def _tick(self):
        self._timer_val -= 1
        self.timer_bar.setValue(self._timer_val)
        pct = self._timer_val / (timer_secs() * 10)
        col = GREEN if pct > .5 else ORANGE if pct > .25 else RED
        self.timer_bar.setStyleSheet(
            f"QProgressBar::chunk {{ background:{col}; border-radius:4px; }}"
        )
        if sfx_enabled() and self._timer_val % 10 == 0 and pct < 0.3:
            play_sfx("tick", sfx_vol() * 0.5)
        if self._timer_val <= 0:
            self._timer.stop()
            if not self.answered:
                self._answer(-1)

    def _next(self):
        self.cur += 1; self._update_progress(); self._show_q()

    def _update_progress(self):
        total = len(self.words); done = self.cur; wrong = done - self.correct
        if self.is_infini:
            self.progress.setRange(0,0)
        else:
            self.progress.setRange(0, total); self.progress.setValue(done)
            self.progress.setFormat(f"  {done} / {total}")
        self.score_lbl.setText(f"✓ {self.correct}   ✗ {wrong}")

    def _play_tts(self):
        if self.cur >= len(self.words): return
        text = self.words[self.cur]["kana"] or self.words[self.cur]["kanji"] or ""
        if not text or (self._tts_thread and self._tts_thread.isRunning()): return
        self._tts_thread = TTSThread(text, tts_vol())
        self._tts_thread.error_signal.connect(lambda m: self.feedback.setText(m))
        self._tts_thread.start()

    def _play_tts_safe(self, expected_index):
        """Joue le TTS uniquement si l'utilisateur n'a pas cliqué sur Suivant entre temps."""
        if self.cur == expected_index:
            self._play_tts()

    def _pause(self):
        self._timer.stop()
        state = {
            "words": self.words, "cur": self.cur, "correct": self.correct,
            "session_id": self.session_id, "timer_val": getattr(self, "_timer_val", 0)
        }
        db.pause_session(self.session_id, len(self.words), self.correct, state)
        QMessageBox.information(self, "Quiz en pause", 
            "La session a été mise en pause.\nVous la retrouverez dans l'onglet Statistiques (Historique) pour la continuer.")
        self.session_ended.emit({"total": 0, "correct": 0, "pct": 0, "paused": True})

    def _end(self):
        self._timer.stop()
        total = self.cur; pct = round(self.correct/total*100) if total else 0
        if self.session_id:
            db.finish_session(self.session_id, total, self.correct)
        self.session_ended.emit({"total":total,"correct":self.correct,"pct":pct, "paused": False})

    # ── Animations ────────────────────────────────────────────────────────────

    def _animate_card_in(self):
        """Fade-in de la carte quand une nouvelle question apparaît."""
        self._fade_anim = FadeAnim(self.card, duration=500, start=0.0, end=1.0)

    def _flash_card(self, ok: bool):
        """Flash vert/rouge de la bordure (double clignotement propre)."""
        color  = GREEN if ok else RED
        bg     = "#071f10" if ok else "#1f0707"
        
        style_on = f"QFrame#card {{ background:{bg}; border-radius:16px; border:2px solid {color}; }}"
        style_off = ""

        delay = 500

        # Séquence de double clignotement
        QTimer.singleShot(delay,       lambda: self.card.setStyleSheet(style_on))
        QTimer.singleShot(delay + 150, lambda: self.card.setStyleSheet(style_off))
        QTimer.singleShot(delay + 300, lambda: self.card.setStyleSheet(style_on))
        QTimer.singleShot(delay + 450, self._reset_card_style)

    def _reset_card_style(self):
        self.card.setStyleSheet("")


# ══════════════════════════════════════════════════════════════════════════════
# QUIZ WIDGET (orchestrateur config ↔ session)
# ══════════════════════════════════════════════════════════════════════════════

class QuizWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.stack = QStackedWidget(); self.session = None
        lay = QVBoxLayout(self); lay.setContentsMargins(0,0,0,0)
        lay.addWidget(self.stack)
        self.config_w = QuizConfigWidget()
        self.config_w.start_quiz.connect(self._start)
        self.stack.addWidget(self.config_w)

    def _start(self, cfg: dict, resume_state: dict = None):
        if resume_state == {}: resume_state = None
        if self.session:
            self.stack.removeWidget(self.session); self.session.deleteLater()
        self.session = QuizSessionWidget(cfg, resume_state)
        self.session.session_ended.connect(self._on_end)
        self.stack.addWidget(self.session)
        self.stack.setCurrentWidget(self.session)

    def _on_end(self, res: dict):
        if res.get("paused"):
            self.config_w.refresh_familles()
            self.stack.setCurrentWidget(self.config_w)
            return
            
        total, correct, pct = res["total"], res["correct"], res["pct"]
        if total > 0:
            emoji = "🏆" if pct >= 80 else "📚" if pct >= 60 else "💪"
            QMessageBox.information(self, "Session terminée",
                f"{emoji}  Score : {correct}/{total}  ({pct}%)\n\n"
                + ("Excellent !" if pct>=80 else "Continue ainsi !" if pct>=60 else "Reviens demain !"))
        self.config_w.refresh_familles()
        self.stack.setCurrentWidget(self.config_w)

    def refresh(self):
        self.config_w.refresh_familles()


# ══════════════════════════════════════════════════════════════════════════════
# KANA QUIZ : SÉLECTION + 4 PHASES
# ══════════════════════════════════════════════════════════════════════════════

class KanaGroupSelector(QWidget):
    """Grille de sélection des groupes kana (liste lisible avec cases à cocher)."""
    selection_changed = pyqtSignal()

    def __init__(self, script: str = "hiragana", parent=None):
        super().__init__(parent)
        self.script   = script
        self.selected : set[str] = set()
        self._checkboxes : dict[str, QCheckBox] = {}
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0,0,0,0)

        # Ajout d'une zone de défilement pour ne jamais manquer de place
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(container)
        lay.setSpacing(24)

        data = kd.HIRAGANA if self.script == "hiragana" else kd.KATAKANA

        for section_name, groups in [
            ("── Basiques ──",               kd.BASIC_GROUPS),
            ("── Dakuten / Handakuten ──",   kd.DAKUTEN_GROUPS),
            ("── Yoon (combinés) ──",        kd.YOON_GROUPS),
        ]:
            sec_lbl = QLabel(section_name)
            sec_lbl.setStyleSheet(f"color:{ACCENT2}; font-size:15px; font-weight:bold; letter-spacing:1px;")
            lay.addWidget(sec_lbl)

            # On utilise une grille de 2 colonnes pour optimiser l'espace horizontal
            grid = QGridLayout()
            grid.setSpacing(12)
            
            row = 0; col = 0
            for g in groups:
                if g not in data: continue
                pairs = data[g]
                
                # Formatage du texte : "あ · い · う · え · お   (a · i · u · e · o)"
                k_str = " · ".join(p[0] for p in pairs)
                r_str = " · ".join(p[1] for p in pairs)
                
                # On crée une grosse case à cocher personnalisée
                chk = QCheckBox(f"  {k_str}   ({r_str})")
                chk.setCursor(Qt.CursorShape.PointingHandCursor)
                
                # Le CSS pour transformer la case en un "bouton/carte" cliquable complet
                chk.setStyleSheet(f"""
                    QCheckBox {{
                        font-size: 16px; padding: 12px; 
                        background: {BG2}; border: 1px solid #252540; border-radius: 8px;
                        color: {TEXT}; font-weight: 500;
                    }}
                    QCheckBox:hover {{ border-color: {ACCENT2}; background: #1a1a30; }}
                    QCheckBox::indicator {{
                        width: 22px; height: 22px; border-radius: 5px;
                        border: 2px solid #2a2a4a; background: {BG};
                    }}
                    QCheckBox::indicator:checked {{
                        background: {ACCENT}; border-color: {ACCENT};
                    }}
                """)
                
                chk.toggled.connect(lambda checked, gr=g: self._toggle(gr, checked))
                self._checkboxes[g] = chk
                
                grid.addWidget(chk, row, col)
                col += 1
                if col > 1:  # Retour à la ligne après 2 colonnes
                    col = 0
                    row += 1

            lay.addLayout(grid)

        lay.addStretch()
        scroll.setWidget(container)
        root.addWidget(scroll)

    def _toggle(self, group: str, checked: bool):
        if checked:
            self.selected.add(group)
        else:
            self.selected.discard(group)
        self.selection_changed.emit()

    def _select_all(self):
        for g, chk in self._checkboxes.items():
            chk.blockSignals(True)
            chk.setChecked(True)
            chk.blockSignals(False)
            self.selected.add(g)
        self.selection_changed.emit()

    def _select_none(self):
        for g, chk in self._checkboxes.items():
            chk.blockSignals(True)
            chk.setChecked(False)
            chk.blockSignals(False)
            self.selected.discard(g)
        self.selection_changed.emit()

    def get_selected_kana(self) -> list[tuple[str,str]]:
        return kd.get_kana_for_groups(list(self.selected), self.script)


class KanaQuizSession(QWidget):
    """Session de quiz kana avec 4 phases d'intensité croissante."""
    session_done = pyqtSignal()

    PHASES = [
        ("Lvl 1", "QCM Kana → Romaji"),
        ("Lvl 2", "QCM Romaji → Kana"),
        ("Lvl 3", "Écriture Kana → Romaji"),
        ("Lvl 4", "Mot composé → Romaji"),
    ]

    def __init__(self, kana_list: list[tuple[str,str]], phases: list[int], parent=None):
        super().__init__(parent)
        self.kana_list  = kana_list
        self.phases     = phases   # ex: [0,1,2,3] ou subset
        self.phase_idx  = 0
        self.correct    = 0
        self.total      = 0
        self._tts       = None
        self._build()
        self._start_phase()

    def _build(self):
        root = QVBoxLayout(self)
        root.setSpacing(12); root.setContentsMargins(20,14,20,14)

        top = QHBoxLayout()
        self.btn_quit = QPushButton("✕ Quitter")
        self.btn_quit.setFixedWidth(110)
        self.btn_quit.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_quit.setStyleSheet(f"""
            QPushButton {{
                background: transparent; color: {ACCENT};
                border: 2px solid #3a0d0d; border-radius: 8px; font-weight: bold;
            }}
            QPushButton:hover {{
                background: {ACCENT}; color: #fff; border: 2px solid {ACCENT};
            }}
        """)
        self.btn_quit.clicked.connect(self.session_done)
        top.addWidget(self.btn_quit)

        self.progress = QProgressBar(); self.progress.setFixedHeight(18)
        top.addWidget(self.progress)

        self.score_lbl = QLabel("✓ 0  ✗ 0")
        self.score_lbl.setStyleSheet("font-size:15px; font-weight:bold;")
        self.score_lbl.setFixedWidth(130)
        self.score_lbl.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)
        top.addWidget(self.score_lbl)
        root.addLayout(top)

        self.phase_lbl = QLabel("")
        self.phase_lbl.setStyleSheet(f"color:{ACCENT2}; font-size:13px; font-weight:bold;")
        self.phase_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.phase_lbl)

        # Carte kana
        self.card = card_frame(); self.card.setMinimumHeight(180)
        cl = QVBoxLayout(self.card); cl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.q_label = QLabel("")
        self.btn_tts = QPushButton("🔊")
        self.btn_tts.setFixedSize(44, 44)
        self.btn_tts.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_tts.setStyleSheet("""
            QPushButton { font-size:24px; background:transparent; border:none; } 
            QPushButton:hover { background:#252540; border-radius:22px; }
        """)
        self.btn_tts.clicked.connect(self._play_tts)
        
        # On ajoute le bouton au layout de la carte (assure-toi que "cl" ou "kl" 
        # est bien le nom du layout dans ton code actuel, sinon remplace-le !)
        cl.addWidget(self.btn_tts, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.q_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.q_label.setWordWrap(True)
        self.q_label.setStyleSheet("font-size:72px; font-weight:bold; color:#fff;")
        cl.addWidget(self.q_label)
        root.addWidget(self.card)

        # QCM
        self.qcm_widget = QWidget()
        qg = QGridLayout(self.qcm_widget); qg.setSpacing(10)
        self.ans_btns = []
        for i in range(4):
            b = QPushButton(); b.setMinimumHeight(62); b.setStyleSheet(BTN_ANS)
            b.clicked.connect(lambda _, idx=i: self._answer_qcm(idx))
            qg.addWidget(b, i//2, i%2); self.ans_btns.append(b)
        root.addWidget(self.qcm_widget)

        # Écriture
        self.write_widget = QWidget()
        wl = QVBoxLayout(self.write_widget); wl.setSpacing(8)
        self.write_input = QLineEdit()
        self.write_input.setPlaceholderText("Romaji…")
        self.write_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.write_input.setStyleSheet("font-size:24px; padding:14px; border:2px solid #2a2a4a; border-radius:10px;")
        self.write_input.returnPressed.connect(self._answer_write)
        wl.addWidget(self.write_input)
        self.btn_validate = accent_btn("✓  Valider", ACCENT2)
        self.btn_validate.clicked.connect(self._answer_write)
        wl.addWidget(self.btn_validate, alignment=Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.write_widget)

        self.feedback = QLabel("")
        self.feedback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.feedback.setStyleSheet("font-size:14px; font-weight:bold;")
        self.feedback.setFixedHeight(30) # <--- Fixe la hauteur
        root.addWidget(self.feedback)

        self.btn_next = QPushButton("Suivant  →")
        self.btn_next.setStyleSheet(f"background:{BG4}; font-size:15px; font-weight:bold; padding:10px 40px; border-radius:9px;")
        
        sp = self.btn_next.sizePolicy()
        sp.setRetainSizeWhenHidden(True)
        self.btn_next.setSizePolicy(sp)
        
        self.btn_next.setVisible(False)
        self.btn_next.clicked.connect(self._next)
        root.addWidget(self.btn_next, alignment=Qt.AlignmentFlag.AlignCenter)

    # ── Logique phases ────────────────────────────────────────────────────────

    def _start_phase(self):
        if self.phase_idx >= len(self.phases):
            self._show_results(); return

        ph = self.phases[self.phase_idx]
        self.phase_lbl.setText(f"{self.PHASES[ph][0]} — {self.PHASES[ph][1]}")
        self.queue = list(self.kana_list); random.shuffle(self.queue)
        self.q_idx = 0; self.ph_correct = 0
        self.progress.setRange(0, len(self.queue)); self.progress.setValue(0)
        self._show_q()

    def _show_q(self):
        if self.q_idx >= len(self.queue):
            # Récap phase
            pct = round(self.ph_correct / len(self.queue) * 100) if self.queue else 0
            QMessageBox.information(self, f"Phase {self.phases[self.phase_idx]+1} terminée",
                f"Score : {self.ph_correct}/{len(self.queue)} ({pct}%)\n\n"
                + ("Parfait ! Passons à la phase suivante." if pct >= 80 else "Continue, la prochaine phase t'attend !"))
            self.phase_idx += 1; self._start_phase(); return

        ph        = self.phases[self.phase_idx]
        kana, rom = self.queue[self.q_idx]
        is_write  = ph in (2, 3)
        is_word   = ph == 3

        self.qcm_widget.setVisible(not is_write)
        self.write_widget.setVisible(is_write)
        self.feedback.setText(""); self.btn_next.setVisible(False)
        self.btn_tts.setVisible(False)
        self.progress.setValue(self.q_idx)

        if is_word:
            # Phase 4 : combiner 2 kana
            if len(self.kana_list) >= 2:
                k2, r2 = random.choice([k for k in self.kana_list if k[0] != kana])
                self.current_kana   = kana + k2
                self.current_romaji = rom + r2
            else:
                self.current_kana   = kana
                self.current_romaji = rom
            self.q_label.setText(self.current_kana)
            self.write_input.clear(); self.write_input.setEnabled(True)
            self.btn_validate.setEnabled(True)
            QTimer.singleShot(100, self.write_input.setFocus)
        elif is_write:
            self.current_kana   = kana; self.current_romaji = rom
            self.q_label.setText(kana); self.q_label.setStyleSheet("font-size:72px; font-weight:bold; color:#fff;")
            self.write_input.clear(); self.write_input.setEnabled(True)
            self.btn_validate.setEnabled(True)
            QTimer.singleShot(100, self.write_input.setFocus)
        elif ph == 0:  # kana → romaji
            self.current_kana   = kana; self.current_romaji = rom
            self.q_label.setText(kana); self.q_label.setStyleSheet("font-size:72px; font-weight:bold; color:#fff;")
            pool    = [p for p in self.kana_list if p[0] != kana]
            wrongs  = random.sample(pool, min(3, len(pool)))
            choices = [rom] + [w[1] for w in wrongs]
            while len(choices) < 4: choices.append("?")
            random.shuffle(choices)
            self.correct_idx = choices.index(rom)
            for btn, c in zip(self.ans_btns, choices):
                btn.setText(c); btn.setEnabled(True); btn.setStyleSheet(BTN_ANS)
        else:  # ph == 1 : romaji → kana
            self.current_kana   = kana; self.current_romaji = rom
            self.q_label.setText(rom); self.q_label.setStyleSheet("font-size:44px; font-weight:bold; color:#fff;")
            pool    = [p for p in self.kana_list if p[0] != kana]
            wrongs  = random.sample(pool, min(3, len(pool)))
            choices = [kana] + [w[0] for w in wrongs]
            while len(choices) < 4: choices.append("?")
            random.shuffle(choices)
            self.correct_idx = choices.index(kana)
            for btn, c in zip(self.ans_btns, choices):
                btn.setText(c); btn.setEnabled(True); btn.setStyleSheet(BTN_ANS)
                btn.setStyleSheet(BTN_ANS + "QPushButton { font-size:30px; }")

    def _answer_qcm(self, idx: int):
        ok = (idx == self.correct_idx)
        for i, btn in enumerate(self.ans_btns):
            btn.setEnabled(False)
            if i == self.correct_idx:       btn.setStyleSheet(BTN_ANS_OK)
            elif i == idx and not ok:       btn.setStyleSheet(BTN_ANS_FAIL)
        self._process(ok)

    def _answer_write(self):
        typed = self.write_input.text().strip()
        if not typed: return
        self.write_input.setEnabled(False); self.btn_validate.setEnabled(False)
        ph = self.phases[self.phase_idx]
        if ph == 3:
            ok = kd.check_romaji(typed, self.current_romaji)
        else:
            ok = kd.check_romaji(typed, self.current_romaji)
        if not ok:
            self.write_input.setStyleSheet("font-size:24px; padding:14px; border:2px solid " + RED + "; border-radius:10px;")
        else:
            self.write_input.setStyleSheet("font-size:24px; padding:14px; border:2px solid " + GREEN + "; border-radius:10px;")
        self._process(ok)

    def _process(self, ok: bool):
        self.total += 1
        if ok:
            self.correct += 1; self.ph_correct += 1
            if sfx_enabled(): play_sfx("correct", sfx_vol())
            self.feedback.setText(f"✅  Correct !  {self.current_kana} = {self.current_romaji}")
            self.feedback.setStyleSheet(f"font-size:14px; color:{GREEN};")
        else:
            if sfx_enabled(): play_sfx("wrong", sfx_vol())
            self.feedback.setText(f"❌  {self.current_kana} = {self.current_romaji}")
            self.feedback.setStyleSheet(f"font-size:14px; color:{RED};")
        # Flash carte
        color = GREEN if ok else RED
        bg    = "#071f10" if ok else "#1f0707"
        style_on = f"QFrame#card {{ background:{bg}; border-radius:16px; border:2px solid {color}; }}"
        style_off = ""

        delay = 500 
        
        QTimer.singleShot(delay,       lambda: self.card.setStyleSheet(style_on))
        QTimer.singleShot(delay + 150, lambda: self.card.setStyleSheet(style_off))
        QTimer.singleShot(delay + 300, lambda: self.card.setStyleSheet(style_on))
        QTimer.singleShot(delay + 450, lambda: self.card.setStyleSheet(style_off))

        w = len(self.queue)
        self.score_lbl.setText(f"✓ {self.correct}  ✗ {self.total-self.correct}")
        self.btn_next.setVisible(True)
        
        # Auto-play du TTS sécurisé
        if auto_tts():
            expected_idx = self.q_idx # On mémorise le numéro du kana actuel
            delay = 1000 if ok else 1200
            QTimer.singleShot(delay, lambda: self._play_tts_safe(expected_idx))

    def _next(self):
        self.q_idx += 1
        self.write_input.setStyleSheet("font-size:24px; padding:14px; border:2px solid #2a2a4a; border-radius:10px;")
        self._show_q()

    def _show_results(self):
        pct = round(self.correct / self.total * 100) if self.total else 0
        QMessageBox.information(self, "🎌 Session Kana terminée",
            f"Score final : {self.correct}/{self.total} ({pct}%)\n\n"
            + ("Parfait ! Tu maîtrises ces kana ! 🏆" if pct>=90 else
               "Très bien ! Continue à pratiquer ! 📚" if pct>=70 else
               "Reviens demain pour consolider ! 💪"))
        self.session_done.emit()

    def _play_tts(self):
        """Lance la lecture audio du kana ou du mot actuel."""
        if not hasattr(self, 'current_kana') or not self.current_kana:
            return
        if hasattr(self, '_tts') and self._tts and self._tts.isRunning():
            return
            
        self._tts = TTSThread(self.current_kana, tts_vol())
        self._tts.start() 

    def _play_tts_safe(self, expected_index):
        """Joue le TTS uniquement si on est toujours sur la même question."""
        if self.q_idx == expected_index:
            self._play_tts()


class KanaQuizWidget(QWidget):
    """Onglet Quiz Kana complet avec sélection + session."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.stack   = QStackedWidget()
        self.session = None
        lay = QVBoxLayout(self); lay.setContentsMargins(0,0,0,0)
        lay.addWidget(self.stack)
        self._build_selection()
        self.stack.setCurrentIndex(0)

    def _build_selection(self):
        sel_w = QWidget()
        root  = QHBoxLayout(sel_w)   # Layout HORIZONTAL : config gauche, grille droite
        root.setSpacing(0); root.setContentsMargins(0,0,0,0)

        # ── PANNEAU GAUCHE : configuration ────────────────────────────────────
        left = QWidget(); 
        left.setFixedWidth(240) # <--- RÉDUIT : on passe de 280 à 240 pixels de large
        left.setStyleSheet(f"background:{BG2}; border-right:1px solid #1e1e38;")
        ll = QVBoxLayout(left); ll.setContentsMargins(20,20,20,20); ll.setSpacing(16)

        t = QLabel("🔤  Quiz Kana")
        t.setObjectName("title"); ll.addWidget(t)
        ll.addWidget(h_sep())

        # Script selector (2 gros boutons empilés)
        script_lbl = QLabel("Script")
        # Police augmentée de 11px à 13px
        script_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; font-weight:bold; letter-spacing:1px;")
        ll.addWidget(script_lbl)

        script_row = QVBoxLayout() # <--- CHANGEMENT : QVBoxLayout (Vertical) au lieu de QHBoxLayout
        script_row.setSpacing(8)
        self.btn_hira = QPushButton("ひ  Hiragana")
        self.btn_kata = QPushButton("カ  Katakana")
        for b in (self.btn_hira, self.btn_kata):
            b.setCheckable(True)
            b.setFixedHeight(40)
            b.setStyleSheet(f"""
                QPushButton {{
                    background:{BG3}; color:{TEXT_DIM}; border:1px solid #252540;
                    border-radius:8px; font-size:15px; font-weight:bold; /* Police augmentée de 13 à 15px */
                }}
                QPushButton:checked {{
                    background:{ACCENT2}22; color:{ACCENT2};
                    border:1px solid {ACCENT2};
                }}
                QPushButton:hover {{ background:#1e2a40; color:{TEXT}; }}
            """)
        self.btn_hira.setChecked(True)
        self.btn_hira.clicked.connect(lambda: self._switch_script("hiragana"))
        self.btn_kata.clicked.connect(lambda: self._switch_script("katakana"))
        script_row.addWidget(self.btn_hira); script_row.addWidget(self.btn_kata)
        ll.addLayout(script_row)

        # Phases
        phase_lbl = QLabel("Phases d'entraînement")
        # Police augmentée de 11 à 13px
        phase_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; font-weight:bold; letter-spacing:1px;")
        ll.addWidget(phase_lbl)

        self.phase_checks = []
        phase_descs = [
            ("Lvl 1", "QCM : Kana → Romaji"),
            ("Lvl 2", "QCM : Romaji → Kana"),
            ("Lvl 3", "Écriture : Kana → Romaji"),
            ("Lvl 4", "Mot composé → Romaji"),
        ]
        for i, (ph, desc) in enumerate(phase_descs):
            chk = QCheckBox(f"{ph}  –  {desc}")
            chk.setToolTip(desc); chk.setChecked(i < 2)
            chk.setStyleSheet("font-size:14px;") # Police augmentée de 12 à 14px
            self.phase_checks.append(chk); ll.addWidget(chk)

        ll.addWidget(h_sep())

        # Sélection rapide
        sel_lbl = QLabel("Sélection rapide")
        sel_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; font-weight:bold; letter-spacing:1px;")
        ll.addWidget(sel_lbl)

        sel_row = QHBoxLayout(); sel_row.setSpacing(8)
        b_all  = QPushButton("☑ Tout")
        b_none = QPushButton("☐ Rien")
        for b in (b_all, b_none):
            b.setFixedHeight(32)
            b.setStyleSheet(f"font-size:19px; padding:4px 12px; border-radius:7px;") # Augmenté à 14px
        b_all.clicked.connect(self._select_all)
        b_none.clicked.connect(self._select_none)
        sel_row.addWidget(b_all); sel_row.addWidget(b_none); sel_row.addStretch()
        ll.addLayout(sel_row)

        self.info_kana = QLabel("0 kana sélectionné(s)")
        self.info_kana.setStyleSheet(f"color:{TEXT_DIM}; font-size:14px;") # Augmenté à 14px
        ll.addWidget(self.info_kana)

        ll.addStretch()

        self.start_btn = accent_btn("▶  Démarrer")
        self.start_btn.setFixedHeight(44)
        self.start_btn.clicked.connect(self._start_session)
        ll.addWidget(self.start_btn)

        root.addWidget(left)

        # ── PANNEAU DROIT : grille kana ───────────────────────────────────────
        right = QWidget()
        right.setStyleSheet("background:transparent;")
        rl = QVBoxLayout(right); rl.setContentsMargins(16,16,16,16); rl.setSpacing(10)

        grid_title = QLabel("Groupes à réviser")
        grid_title.setStyleSheet(f"color:{TEXT_DIM}; font-size:11px; font-weight:bold; letter-spacing:1px;")
        rl.addWidget(grid_title)

        # Grille kana compacte (boutons 44x44)
        self.grid_widget = QWidget()
        rl.addWidget(self.grid_widget)

        # Init avec hiragana
        self._current_script = "hiragana"
        self.sel_h = KanaGroupSelector("hiragana")
        self.sel_k = KanaGroupSelector("katakana")
        self.sel_h.selection_changed.connect(self._update_kana_count)
        self.sel_k.selection_changed.connect(self._update_kana_count)
        self._active_selector = self.sel_h

        # Remplir la grille avec le sélecteur courant
        self._refresh_grid()

        root.addWidget(right)
        self.stack.addWidget(sel_w)

    def _refresh_grid(self):
        """Remet le sélecteur kana courant dans le panneau droit."""
        # Approche propre sans sip : utiliser un QStackedWidget interne
        if not hasattr(self, "_grid_stack"):
            # Créer le stack la première fois
            self._grid_stack = QStackedWidget(self.grid_widget)
            self._grid_stack.addWidget(self.sel_h)   # index 0
            self._grid_stack.addWidget(self.sel_k)   # index 1
            lay = QVBoxLayout(self.grid_widget)
            lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)
            lay.addWidget(self._grid_stack)

        idx = 0 if self._active_selector is self.sel_h else 1
        self._grid_stack.setCurrentIndex(idx)
        self._update_kana_count()

    def _switch_script(self, script: str):
        self._current_script = script
        self._active_selector = self.sel_h if script == "hiragana" else self.sel_k
        self.btn_hira.setChecked(script == "hiragana")
        self.btn_kata.setChecked(script == "katakana")
        self._refresh_grid()

    def _select_all(self):
        self._active_selector._select_all()

    def _select_none(self):
        self._active_selector._select_none()

    def _update_kana_count(self):
        hira_count = len(self.sel_h.get_selected_kana())
        kata_count = len(self.sel_k.get_selected_kana())
        total = hira_count + kata_count
        
        self.info_kana.setText(f"{total} kana sélectionné(s)")

    def _start_session(self):
        kana = self.sel_h.get_selected_kana() + self.sel_k.get_selected_kana()
        phases = [i for i, chk in enumerate(self.phase_checks) if chk.isChecked()]
        if not kana:
            QMessageBox.warning(self, "Aucun kana", "Sélectionnez au moins un groupe de kana.")
            return
        if not phases:
            QMessageBox.warning(self, "Aucune phase", "Cochez au moins une phase d'entraînement.")
            return
        if self.session:
            self.stack.removeWidget(self.session); self.session.deleteLater()
        self.session = KanaQuizSession(kana, phases)
        self.session.session_done.connect(lambda: self.stack.setCurrentIndex(0))
        self.stack.addWidget(self.session)
        self.stack.setCurrentWidget(self.session)




# ══════════════════════════════════════════════════════════════════════════════
# KANJI API (kanjiapi.dev)
# ══════════════════════════════════════════════════════════════════════════════

KANJI_LISTS = {
    "JLPT N5 (Débutant)": "jlpt-5",
    "JLPT N4 (Basique)": "jlpt-4",
    "JLPT N3 (Intermédiaire)": "jlpt-3",
    "JLPT N2 (Avancé)": "jlpt-2",
    "JLPT N1 (Courant)": "jlpt-1",
    "Tous les Joyo (2136 kanji)": "joyo"
}

class KanjiApiThread(QThread):
    result_ready = pyqtSignal(dict)
    error        = pyqtSignal(str)

    def __init__(self, url: str, parent=None):
        super().__init__(parent); self.url = url

    def run(self):
        try:
            req = urllib_request.Request(self.url, headers={"User-Agent":"JapaneseFlashcard/2.0"})
            with urllib_request.urlopen(req, timeout=6) as resp:
                data = json.loads(resp.read().decode())
                # L'API renvoie parfois juste une liste (au lieu d'un dictionnaire)
                # On l'encapsule proprement pour PyQt
                if isinstance(data, list):
                    self.result_ready.emit({"list": data})
                else:
                    self.result_ready.emit(data)
        except Exception as e:
            self.error.emit(str(e))


class KanjiWidget(QWidget):
    """Onglet Kanji via kanjiapi.dev (Basé sur les niveaux scolaires / Joyo)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.kanji_list: list[str] = []
        self.cur_idx    = 0
        self._api_thread= None
        self._tts       = None
        self._build()
        QTimer.singleShot(100, self._load_level)

    def _build(self):
        root = QVBoxLayout(self)
        root.setSpacing(14); root.setContentsMargins(20,16,20,16)

        t = QLabel("🈯  Kanji (kanjiapi.dev)")
        t.setObjectName("title"); root.addWidget(t); root.addWidget(h_sep())

        # Config
        cfg_row = QHBoxLayout()
        self.level_cb = QComboBox()
        self.level_cb.addItems(list(KANJI_LISTS.keys()))
        self.level_cb.setMinimumWidth(180)
        cfg_row.addWidget(QLabel("Sélection :"))
        cfg_row.addWidget(self.level_cb)
        btn_load = accent_btn("📥 Charger", ACCENT2)
        btn_load.clicked.connect(self._load_level)
        cfg_row.addWidget(btn_load)
        cfg_row.addStretch()
        root.addLayout(cfg_row)

        self.status_lbl = QLabel("Sélectionnez un niveau et cliquez sur Charger.")
        self.status_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;")
        root.addWidget(self.status_lbl)

        # Navigation
        nav = QHBoxLayout()
        nav_style = f"""
            QPushButton {{
                background: transparent; color: {TEXT};
                border: 2px solid {BG4}; border-radius: 8px; font-weight: bold;
            }}
            QPushButton:hover {{
                background: {BG4}; border: 2px solid {ACCENT2};
            }}
            QPushButton:disabled {{
                border: 2px solid #1a1a38; color: {TEXT_DIM};
            }}
        """

        self.btn_prev = QPushButton("← Précédent"); self.btn_prev.setEnabled(False)
        self.btn_prev.setStyleSheet(nav_style)
        self.btn_prev.clicked.connect(self._prev)
        
        self.idx_lbl  = QLabel("—"); self.idx_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.idx_lbl.setStyleSheet(f"color:{TEXT_DIM};")
        
        self.btn_next = QPushButton("Suivant →"); self.btn_next.setEnabled(False)
        self.btn_next.setStyleSheet(nav_style)
        self.btn_next.clicked.connect(self._next_k)
        
        nav.addWidget(self.btn_prev); nav.addStretch()
        nav.addWidget(self.idx_lbl); nav.addStretch()
        nav.addWidget(self.btn_next)
        root.addLayout(nav)

        # Carte kanji
        self.kanji_card = card_frame(glow=True)
        self.kanji_card.setMinimumHeight(380)
        kl = QVBoxLayout(self.kanji_card); kl.setAlignment(Qt.AlignmentFlag.AlignCenter); kl.setSpacing(12)

        self.kanji_char = QLabel("—")
        self.kanji_char.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.kanji_char.setStyleSheet("font-size:100px; font-weight:bold; color:#fff;")
        kl.addWidget(self.kanji_char)

        self.stroke_lbl = QLabel("")
        self.stroke_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.stroke_lbl.setStyleSheet(f"font-size:13px; color:{TEXT_DIM};")
        kl.addWidget(self.stroke_lbl)

        kl.addWidget(h_sep())

        readings_row = QHBoxLayout()
        for attr, title, color in [
            ("onyomi_lbl",  "音読み Onyomi",  ACCENT2),
            ("kunyomi_lbl", "訓読み Kunyomi", ACCENT),
        ]:
            box = QGroupBox(title); box.setStyleSheet(f"QGroupBox::title {{ color:{color}; }}")
            bl  = QVBoxLayout(box)
            lbl_w = QLabel("—")
            lbl_w.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_w.setStyleSheet("font-size:20px; font-weight:bold;")
            lbl_w.setWordWrap(True)
            bl.addWidget(lbl_w); setattr(self, attr, lbl_w)
            readings_row.addWidget(box)
        kl.addLayout(readings_row)

        self.meanings_lbl = QLabel("—")
        self.meanings_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.meanings_lbl.setStyleSheet("font-size:17px;")
        self.meanings_lbl.setWordWrap(True)
        kl.addWidget(self.meanings_lbl)

        # TTS
        btn_tts_k = QPushButton("🔊 Écouter")
        btn_tts_k.setFixedWidth(130)
        btn_tts_k.clicked.connect(self._play_tts)
        kl.addWidget(btn_tts_k, alignment=Qt.AlignmentFlag.AlignCenter)

        root.addWidget(self.kanji_card)
        root.addStretch()

    def _load_level(self):
        label = self.level_cb.currentText()
        endpoint = KANJI_LISTS[label]
        self.status_lbl.setText(f"Chargement de la liste ({label})…")
        
        # On appelle le VRAI endpoint (ex: /v1/kanji/grade-1)
        t = KanjiApiThread(f"https://kanjiapi.dev/v1/kanji/{endpoint}")
        t.result_ready.connect(self._on_list)
        t.error.connect(lambda e: self.status_lbl.setText(f"Erreur réseau : {e}"))
        self._api_thread = t; t.start()

    def _on_list(self, data):
        self.kanji_list = data.get("list", [])
        random.shuffle(self.kanji_list)
        self.cur_idx = 0
        self.status_lbl.setText(f"{len(self.kanji_list)} kanji chargés avec succès !")
        self.btn_prev.setEnabled(True); self.btn_next.setEnabled(True)
        self._show_kanji()

    def _show_kanji(self):
        if not self.kanji_list: return
        kanji = self.kanji_list[self.cur_idx]
        self.idx_lbl.setText(f"{self.cur_idx+1} / {len(self.kanji_list)}")
        self.kanji_char.setText("⏳")
        self.onyomi_lbl.setText("…"); self.kunyomi_lbl.setText("…")
        self.meanings_lbl.setText("…"); self.stroke_lbl.setText("")
        
        # Encodage sécurisé du Kanji pour l'URL
        from urllib.parse import quote
        safe_kanji = quote(kanji)
        
        t = KanjiApiThread(f"https://kanjiapi.dev/v1/kanji/{safe_kanji}")
        t.result_ready.connect(self._on_kanji)
        t.error.connect(lambda e: self.kanji_char.setText("❌"))
        self._api_thread = t; t.start()

    def _on_kanji(self, d: dict):
        self.kanji_char.setText(d.get("kanji","?"))
        on  = "、".join(d.get("on_readings",[])) or "—"
        kun = "、".join(d.get("kun_readings",[])) or "—"
        self.onyomi_lbl.setText(on); self.kunyomi_lbl.setText(kun)
        meanings = " / ".join(d.get("meanings",[])[:5]) or "—"
        self.meanings_lbl.setText(meanings)
        
        # On affiche le nombre de traits et le niveau JLPT s'il est connu !
        sc = d.get("stroke_count")
        jlpt = d.get("jlpt")
        jlpt_str = f"  •  Niveau JLPT N{jlpt}" if jlpt else ""
        self.stroke_lbl.setText(f"✏️ {sc} traits{jlpt_str}" if sc else "")

    def _prev(self):
        if self.kanji_list and self.cur_idx > 0:
            self.cur_idx -= 1; self._show_kanji()

    def _next_k(self):
        if self.kanji_list and self.cur_idx < len(self.kanji_list)-1:
            self.cur_idx += 1; self._show_kanji()

    def _play_tts(self):
        kanji = self.kanji_char.text()
        if kanji in ("—","❌","⏳"): return
        if self._tts and self._tts.isRunning(): return
        self._tts = TTSThread(kanji, tts_vol())
        self._tts.start()


# ══════════════════════════════════════════════════════════════════════════════
# ONGLET MES CARTES (CRUD + TTS + Focus)
# ══════════════════════════════════════════════════════════════════════════════

class EditWordDialog(QDialog):
    """Dialogue d'ajout / modification d'une carte."""
    def __init__(self, word=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Modifier la carte" if word else "Ajouter une carte")
        self.setMinimumWidth(480); self.setModal(True)
        lay = QFormLayout(self); lay.setSpacing(12); lay.setContentsMargins(20,20,20,20)

        def inp(text=""):
            l = QLineEdit(text); l.setMinimumWidth(300); return l

        self.f_kana  = inp(word["kana"]        if word else "")
        self.f_kanji = inp(word["kanji"]       if word else "")
        self.f_romaji= inp(word["romaji"]      if word else "")
        self.f_trad  = inp(word["traduction"]  if word else "")
        self.f_fam   = inp(word["famille"]     if word else "")
        self.f_sens  = inp(word["sens_exemple"]if word else "")

        for label, field, required in [
            ("Kana *",         self.f_kana,  True),
            ("Kanji",          self.f_kanji, False),
            ("Romaji",         self.f_romaji,False),
            ("Traduction *",   self.f_trad,  True),
            ("Famille / Type", self.f_fam,   False),
            ("Sens / Exemple", self.f_sens,  False),
        ]:
            lbl = QLabel(label)
            if required: lbl.setStyleSheet(f"color:{ACCENT};")
            lay.addRow(lbl, field)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self._validate)
        btns.rejected.connect(self.reject)
        lay.addRow(btns)

    def _validate(self):
        if not self.f_kana.text().strip() or not self.f_trad.text().strip():
            QMessageBox.warning(self, "Champs requis", "Kana et Traduction sont obligatoires.")
            return
        self.accept()

    def values(self) -> dict:
        return {
            "kana":         self.f_kana.text().strip(),
            "kanji":        self.f_kanji.text().strip(),
            "romaji":       self.f_romaji.text().strip(),
            "traduction":   self.f_trad.text().strip(),
            "famille":      self.f_fam.text().strip() or "Autre",
            "sens_exemple": self.f_sens.text().strip(),
        }


class LevelPickerDialog(QDialog):
    def __init__(self, word_id: int, current: int, parent=None):
        super().__init__(parent)
        self.word_id = word_id
        self.setWindowTitle("Modifier le niveau"); self.setModal(True); self.setMinimumWidth(280)
        lay = QVBoxLayout(self); lay.setSpacing(12); lay.setContentsMargins(20,20,20,20)
        lay.addWidget(QLabel(f"Niveau actuel : {current} — {db.LEVEL_NAMES[current]}"))
        self.combo = QComboBox()
        for lvl, name in db.LEVEL_NAMES.items():
            self.combo.addItem(f"Niveau {lvl} — {name}", lvl)
        self.combo.setCurrentIndex(current); lay.addWidget(self.combo)
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self._apply); btns.rejected.connect(self.reject)
        lay.addWidget(btns)

    def _apply(self):
        db.set_word_level(self.word_id, self.combo.currentData()); self.accept()


class CardsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); self._build(); self.refresh()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16,16,16,16); root.setSpacing(10)

        # Titre + bouton Ajouter
        title_row = QHBoxLayout()
        t = QLabel("📚  Mes Cartes"); t.setObjectName("title")
        title_row.addWidget(t); title_row.addStretch()
        btn_add = accent_btn("＋  Ajouter", ACCENT2)
        btn_add.clicked.connect(self._add_word)
        title_row.addWidget(btn_add)
        root.addLayout(title_row); root.addWidget(h_sep())

        # Barre filtres
        bar = QHBoxLayout(); bar.setSpacing(8)
        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍  Kana, kanji, traduction…")
        self.search.setMinimumWidth(240); self.search.textChanged.connect(self.refresh)
        bar.addWidget(self.search, 2)
        self.fam_cb = QComboBox(); self.fam_cb.setMinimumWidth(150)
        self.fam_cb.currentTextChanged.connect(self.refresh); bar.addWidget(self.fam_cb, 1)
        self.level_cb = QComboBox()
        self.level_cb.addItem("Tous les niveaux")
        for lvl, name in db.LEVEL_NAMES.items():
            self.level_cb.addItem(f"Niv. {lvl} — {name}", lvl)
        self.level_cb.currentIndexChanged.connect(self.refresh); bar.addWidget(self.level_cb, 1)
        self.focus_chk = QCheckBox("⭐ Focus seulement")
        self.focus_chk.stateChanged.connect(self.refresh); bar.addWidget(self.focus_chk)
        self.count_lbl = QLabel("")
        self.count_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;"); bar.addWidget(self.count_lbl)
        root.addLayout(bar)

        # Table
        self.table = QTableWidget(); self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(["Kana","Kanji","Romaji","Traduction","Famille","Niveau","⭐","Actions"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self._on_double_click)
        hh = self.table.horizontalHeader()
        #for i, mode in [(0,2),(1,2),(2,2),(3,0),(4,2),(5,2),(6,2),(7,2)]:
        #    hh.setSectionResizeMode(i, QHeaderView.ResizeMode(mode))
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents) # Kana
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents) # Kanji
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents) # Romaji
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)          # Traduction (prend l'espace vide restant)
        hh.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents) # Famille
        hh.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents) # Niveau
        hh.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents) # ⭐ Focus
        hh.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents) # Actions
        root.addWidget(self.table)

    def _refresh_familles(self):
        prev = self.fam_cb.currentText()
        self.fam_cb.blockSignals(True); self.fam_cb.clear()
        self.fam_cb.addItem("Toutes les familles")
        for f in db.get_familles(): self.fam_cb.addItem(f)
        idx = self.fam_cb.findText(prev)
        if idx >= 0: self.fam_cb.setCurrentIndex(idx)
        self.fam_cb.blockSignals(False)

    def refresh(self):
        self._refresh_familles()
        fam   = self.fam_cb.currentText()
        fam   = None if fam.startswith("Toutes") else fam
        search= self.search.text().strip() or None
        lvl   = self.level_cb.itemData(self.level_cb.currentIndex()) if self.level_cb.currentIndex() > 0 else None
        focus = self.focus_chk.isChecked()
        words = db.get_all_words(famille=fam, search=search, level=lvl, focus_only=focus)
        self.count_lbl.setText(f"{len(words)} mot(s)")
        self.table.setRowCount(len(words))

        for r, w in enumerate(words):
            self.table.setRowHeight(r, 42)
            lvl_c = LEVEL_COLORS[min(w["niveau_maitrise"],5)]

            def cell(text):
                item = QTableWidgetItem(str(text) if text else "")
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                return item

            self.table.setItem(r, 0, cell(w["kana"]))
            self.table.setItem(r, 1, cell(w["kanji"]))
            self.table.setItem(r, 2, cell(w["romaji"]))
            self.table.setItem(r, 3, cell(w["traduction"]))
            self.table.setItem(r, 4, cell(w["famille"]))
            lvl_item = QTableWidgetItem(f" {w['niveau_maitrise']} — {db.LEVEL_NAMES[w['niveau_maitrise']]}")
            lvl_item.setForeground(QColor(lvl_c))
            lvl_item.setFlags(lvl_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(r, 5, lvl_item)
            focus_item = QTableWidgetItem("⭐" if w["focus"] else "")
            focus_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            focus_item.setFlags(focus_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(r, 6, focus_item)

            # Actions
            aw = QWidget(); al = QHBoxLayout(aw); al.setContentsMargins(4,2,4,2); al.setSpacing(4)

            def mk_edit(wid):
                def f():
                    word_data = db.get_word_by_id(wid)
                    dlg = EditWordDialog(word_data, self)
                    if dlg.exec() == QDialog.DialogCode.Accepted:
                        v = dlg.values()
                        db.update_word(wid, v["kana"],v["traduction"],v["kanji"],v["romaji"],v["famille"],v["sens_exemple"])
                        self.refresh()
                return f

            def mk_focus(wid):
                def f(): db.toggle_focus(wid); self.refresh()
                return f

            def mk_reset(wid):
                def f(): db.set_word_level(wid,0); self.refresh()
                return f

            def mk_delete(wid):
                def f():
                    if QMessageBox.question(self,"Supprimer ?","Supprimer définitivement cette carte ?",
                                            QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
                        db.delete_word(wid); self.refresh()
                return f

            def mk_tts(wid):
                def f():
                    # Si un son joue déjà, on ignore le clic pour éviter un crash
                    if hasattr(self, 'tts_thread') and self.tts_thread and self.tts_thread.isRunning():
                        return
                        
                    w2 = db.get_word_by_id(wid)
                    text = w2["kana"] or w2["kanji"] if w2 else ""
                    if text:
                        # On attache le thread à "self" !
                        self.tts_thread = TTSThread(text, tts_vol())
                        self.tts_thread.start()
                return f

            for label, tooltip, func, col in [
                ("✎", "Modifier la carte", mk_edit(w["id"]), BG4),
                ("⭐", "Marquer comme 'À Focus'", mk_focus(w["id"]), "#2a2a4a"),
                ("↩", "Réinitialiser le niveau à 0", mk_reset(w["id"]), RED+"33"),
                ("🔊", "Écouter la prononciation", mk_tts(w["id"]), BG3),
                ("✕", "Supprimer définitivement", mk_delete(w["id"]), "#3a0d0d"),
            ]:
                b = QPushButton(label)
                b.setFixedSize(28, 28)
                b.setToolTip(tooltip)  # <--- C'est cette ligne qui fait la magie !
                b.setStyleSheet(f"background:{col}; font-size:13px; border-radius:6px; padding:0;")
                b.clicked.connect(func)
                al.addWidget(b)

            self.table.setCellWidget(r, 7, aw)

    def _add_word(self):
        dlg = EditWordDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            v = dlg.values()
            db.add_word(v["kana"],v["traduction"],v["kanji"],v["romaji"],v["famille"],v["sens_exemple"])
            self.refresh()

    def _on_double_click(self, index):
        row = index.row()
        item0 = self.table.item(row, 0)
        if not item0: return
        words = db.get_all_words(search=item0.text())
        if not words: return
        wid = None
        # Try to match
        trad_item = self.table.item(row, 3)
        trad = trad_item.text() if trad_item else ""
        for w in words:
            if w["kana"] == item0.text() and w["traduction"] == trad:
                wid = w["id"]; break
        if not wid and words: wid = words[0]["id"]
        if wid:
            word_data = db.get_word_by_id(wid)
            dlg = EditWordDialog(word_data, self)
            if dlg.exec() == QDialog.DialogCode.Accepted:
                v = dlg.values()
                db.update_word(wid,v["kana"],v["traduction"],v["kanji"],v["romaji"],v["famille"],v["sens_exemple"])
                self.refresh()



# ══════════════════════════════════════════════════════════════════════════════
# ONGLET STATISTIQUES (heatmap + drill-down)
# ══════════════════════════════════════════════════════════════════════════════

class ActivityHeatmap(QWidget):
    """Heatmap d'activité façon GitHub (Horizontale : Jours en Y, Semaines en X)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.activity: dict[str,int] = {}
        self.setMinimumHeight(160) # Hauteur fixe parfaite pour 7 jours + les mois

    def set_data(self, activity: dict[str,int]):
        self.activity = activity
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        
        # Réglages visuels
        cell = 14  # Taille d'un petit carré
        pad = 4    # Espace entre les carrés
        left_margin = 35
        top_margin = 25
        
        # On calcule combien de semaines on peut faire rentrer dans la largeur !
        # (Maximum 52 semaines = 1 an)
        cols = min(52, (w - left_margin - 10) // (cell + pad))
        rows = 7
        
        today = datetime.now().date()
        # On recule dans le temps en s'alignant sur le lundi
        start = today - timedelta(days=today.weekday() + (cols-1)*7)
        max_v = max(self.activity.values(), default=1)

        p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        
        # 1. Dessin des labels des jours (Lundi, Mercredi, Vendredi) à gauche
        days_abbr = {0: "Lun",1: "Mar", 2: "Mer", 3: "Jeu", 4: "Ven", 5: "Sam", 6: "Dim"}
        p.setPen(QPen(QColor(TEXT_DIM)))
        for r, text in days_abbr.items():
            y = top_margin + r*(cell+pad) + cell - 2
            p.drawText(QRect(0, y-12, left_margin-8, 14), Qt.AlignmentFlag.AlignRight, text)

        last_month = -1
        mois_noms = ["", "Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Aoû", "Sep", "Oct", "Nov", "Déc"]
        
        # 2. Dessin de la grille
        for c in range(cols):
            for r in range(rows):
                date = start + timedelta(days=c*7+r)
                
                # Si la date est dans le futur (ex: le dimanche de la semaine en cours), on ignore
                if date > today:
                    continue
                    
                val = self.activity.get(date.strftime("%Y-%m-%d"), 0)
                x = left_margin + c*(cell+pad)
                y = top_margin + r*(cell+pad)
                
                # Écrire le mois au-dessus de la première semaine du mois
                if r == 0 and date.month != last_month:
                    p.setPen(QPen(QColor(TEXT_DIM)))
                    p.drawText(QRect(x, 0, 40, 20), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom, mois_noms[date.month])
                    last_month = date.month
                
                # Couleur de la case (Noir vide ou Dégradé Vert)
                if val == 0:
                    p.setBrush(QBrush(QColor("#1e1e3a")))
                    p.setPen(Qt.PenStyle.NoPen)
                else:
                    intensity = min(val/max(max_v,1), 1.0)
                    # Dégradé vert style GitHub 
                    r_col = int(22 + intensity*(57 - 22))  
                    g_col = int(40 + intensity*(211 - 40)) 
                    b_col = int(34 + intensity*(83 - 34))
                    p.setBrush(QBrush(QColor(r_col, g_col, b_col)))
                    p.setPen(Qt.PenStyle.NoPen)
                    
                p.drawRoundedRect(x, y, cell, cell, 3, 3)
                
                # Encadrement rouge pour repérer facilement le jour J
                if date == today:
                    p.setPen(QPen(QColor(ACCENT), 1.5))
                    p.setBrush(Qt.BrushStyle.NoBrush)
                    p.drawRoundedRect(x, y, cell, cell, 3, 3)

        p.end()


class BarChart(QWidget):
    def __init__(self, data: list[tuple], colors: list, parent=None):
        super().__init__(parent)
        self.data = data; self.colors = colors
        self.setMinimumHeight(170)

    def paintEvent(self, e):
        if not self.data: return
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h    = self.width(), self.height()
        pad     = 32
        max_v   = max(v for _,v in self.data) or 1
        bar_w   = (w - 2*pad) / len(self.data) - 6

        for i,(label,val) in enumerate(self.data):
            x     = pad + i*((w-2*pad)/len(self.data))
            bar_h = (val/max_v)*(h - pad - 44)
            y     = h - pad - bar_h
            col   = QColor(self.colors[i % len(self.colors)])
            p.setBrush(QBrush(col)); p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(int(x),int(y),int(bar_w),int(bar_h),4,4)
            p.setPen(QPen(QColor(TEXT))); p.setFont(QFont("Arial",9))
            p.drawText(int(x),int(y)-4,int(bar_w),18,Qt.AlignmentFlag.AlignCenter,str(val))
            p.setFont(QFont("Arial",8))
            p.drawText(int(x),h-pad+4,int(bar_w),pad,Qt.AlignmentFlag.AlignCenter,str(label))
        p.end()


class SessionDetailDialog(QDialog):
    """Affiche le détail d'une session (mots réussis / ratés) avec actions rapides."""
    def __init__(self, session_id: int, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Détail de la session")
        self.setMinimumSize(700, 480); self.setModal(True)
        lay = QVBoxLayout(self); lay.setSpacing(10); lay.setContentsMargins(16,16,16,16)

        details = db.get_session_details(session_id)
        ok  = [d for d in details if d["correct"]]
        ko  = [d for d in details if not d["correct"]]

        tab = QTabWidget()
        
        for label, items, color, is_success in [
            (f"✅ Réussis ({len(ok)})",  ok, GREEN, True),
            (f"❌ Ratés ({len(ko)})",    ko, RED,   False),
        ]:
            w = QTableWidget(len(items), 5)
            w.setHorizontalHeaderLabels(["Kana","Kanji","Traduction","Famille", "Action rapide"])
            w.verticalHeader().setVisible(False)
            
            hh = w.horizontalHeader()
            hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
            hh.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
            hh.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)

            w.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            w.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

            for r, d in enumerate(items):
                w.setRowHeight(r, 42) 
                
                for c, key in enumerate(["kana","kanji","traduction","famille"]):
                    w.setItem(r, c, QTableWidgetItem(str(d.get(key, ""))))
                
                # Récupération blindée de l'ID
                wid = d.get("word_id")
                
                btn = QPushButton()
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                
                if is_success:
                    btn.setText("🎓 Maîtriser")
                    btn.setStyleSheet(f"background:#113320; color:{GREEN}; font-weight:bold; border:1px solid {GREEN}; border-radius:6px; padding:4px 10px;")
                    # Le *args empêche PyQt de casser le clic
                    btn.clicked.connect(lambda *args, w_id=wid, b=btn: self._set_mastered(w_id, b))
                else:
                    btn.setText("⭐ À Focus")
                    btn.setStyleSheet(f"background:#332a0d; color:{GOLD}; font-weight:bold; border:1px solid {GOLD}; border-radius:6px; padding:4px 10px;")
                    btn.clicked.connect(lambda *args, w_id=wid, b=btn: self._set_focus(w_id, b))
                    
                cell_widget = QWidget()
                cell_lay = QHBoxLayout(cell_widget)
                cell_lay.setContentsMargins(4, 2, 4, 2)
                cell_lay.addWidget(btn)
                w.setCellWidget(r, 4, cell_widget)

            tab.addTab(w, label)

        lay.addWidget(tab)
        close_btn = accent_btn("Fermer"); close_btn.clicked.connect(self.accept)
        lay.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def _set_mastered(self, wid: int, btn: QPushButton):
        if wid:
            db.set_word_level(wid, 5) 
            btn.setText("✓ Fait")
            btn.setEnabled(False)
            btn.setStyleSheet(f"background:#2a2a4a; color:{TEXT_DIM}; border-radius:6px; padding:4px 10px;")

    def _set_focus(self, wid: int, btn: QPushButton):
        if wid:
            db.toggle_focus(wid)
            btn.setText("✓ Focus actif")
            btn.setEnabled(False)
            btn.setStyleSheet(f"background:#2a2a4a; color:{TEXT_DIM}; border-radius:6px; padding:4px 10px;")

    def _refresh_parent_stats(self):
        if self.parent() and hasattr(self.parent(), "refresh"):
            self.parent().refresh()


class StatsWidget(QWidget):
    request_quiz_action = pyqtSignal(dict, dict)

    def __init__(self, parent=None):
        super().__init__(parent); self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16,16,16,16); root.setSpacing(10)
        t = QLabel("📊  Statistiques"); t.setObjectName("title"); root.addWidget(t)
        root.addWidget(h_sep())
        
        # Création des sous-onglets
        self.tabs = QTabWidget()
        root.addWidget(self.tabs)

        # Onglet 1 : Vue d'ensemble
        self.tab_overview = QWidget()
        self.lay_overview = QVBoxLayout(self.tab_overview); self.lay_overview.setSpacing(20)
        self.lay_overview.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Onglet 2 : Graphiques
        self.tab_charts = QWidget()
        self.lay_charts = QVBoxLayout(self.tab_charts); self.lay_charts.setSpacing(20)
        self.lay_charts.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Onglet 3 : Historique
        self.tab_history = QWidget()
        self.lay_history = QVBoxLayout(self.tab_history); self.lay_history.setSpacing(10)

        # Ajout des onglets à la vue
        self.tabs.addTab(self.tab_overview, "  👁️ Vue d'ensemble  ")
        self.tabs.addTab(self.tab_charts,   "  📈 Graphiques  ")
        self.tabs.addTab(self.tab_history,  "  🕒 Historique  ")

        self.refresh()

    def refresh(self):
        # Nettoyage des layouts avant de les remplir
        for lay in [self.lay_overview, self.lay_charts, self.lay_history]:
            while lay.count():
                item = lay.takeAt(0)
                if item.widget(): item.widget().deleteLater()

        stats = db.get_stats()
        total = stats["total"]; due = stats["due_today"]
        by_lvl= stats["by_level"]; by_fam = stats["by_famille"]
        sess  = stats["sessions"]; focus_c= stats["focus_count"]

        # ═════ ONGLET 1 : VUE D'ENSEMBLE ═════
        
        # ── KPIs
        mastered = sum(c for l,c in by_lvl if l==5)
        new_w    = sum(c for l,c in by_lvl if l==0)
        kpi_row  = QHBoxLayout()
        for val, label, color in [
            (total,    "Total",      ACCENT),
            (due,      "À réviser", ORANGE),
            (mastered, "Maîtrisés", GREEN),
            (focus_c,  "⭐ Focus",  GOLD),
            (new_w,    "Nouveaux",  ACCENT2),
        ]:
            c = card_frame(); cl = QVBoxLayout(c); cl.setSpacing(2)
            v_l = QLabel(str(val)); v_l.setStyleSheet(f"font-size:32px; font-weight:bold; color:{color};")
            v_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            n_l = QLabel(label); n_l.setStyleSheet(f"font-size:12px; color:{TEXT_DIM};")
            n_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(v_l); cl.addWidget(n_l); kpi_row.addWidget(c)
        kw = QWidget(); kw.setLayout(kpi_row); self.lay_overview.addWidget(kw)

        # ── Progression globale
        pct = round(mastered/total*100) if total else 0
        pl  = QLabel(f"Progression globale  —  {mastered}/{total}  ({pct}%)")
        pl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;"); self.lay_overview.addWidget(pl)
        prog = QProgressBar(); prog.setRange(0,total or 1); prog.setValue(mastered)
        prog.setFormat(f"  {pct}%"); prog.setFixedHeight(22); self.lay_overview.addWidget(prog)

        # ── Heatmap activité
        hl = QLabel("🟩 Frise d'activité")
        hl.setStyleSheet("font-size:15px; font-weight:bold;"); self.lay_overview.addWidget(hl)
        hm = ActivityHeatmap()
        
        # On demande 365 jours de données à la base ! (Au lieu de 40 ou 56)
        hm.set_data(db.get_activity_log(365)) 
        
        self.lay_overview.addWidget(hm)
        self.lay_overview.addStretch()
        
        self.lay_overview.addStretch()

        # ═════ ONGLET 2 : GRAPHIQUES ═════
        
        ll = QLabel("Distribution par niveau SRS")
        ll.setStyleSheet("font-size:15px; font-weight:bold;"); self.lay_charts.addWidget(ll)
        lvl_d = {l:0 for l in range(6)}
        for l,c in by_lvl: lvl_d[l] = c
        self.lay_charts.addWidget(BarChart([(db.LEVEL_NAMES[l],lvl_d[l]) for l in range(6)], LEVEL_COLORS))

        if by_fam:
            fl = QLabel("Top familles")
            fl.setStyleSheet("font-size:15px; font-weight:bold;"); self.lay_charts.addWidget(fl)
            self.lay_charts.addWidget(
                BarChart([(f,c) for f,c in by_fam],
                         [ACCENT,ORANGE,GOLD,GREEN,ACCENT2,"#9c27b0","#ff5722","#795548","#607d8b",ACCENT])
            )
        self.lay_charts.addStretch()

        # ═════ ONGLET 3 : HISTORIQUE ═════
        
        # --- En-tête avec titre et bouton Reset ---
        header_row = QHBoxLayout()
        sl = QLabel("Sessions récentes (Double-cliquez pour voir le détail)")
        sl.setStyleSheet("font-size:15px; font-weight:bold;")
        header_row.addWidget(sl)
        header_row.addStretch() 

        btn_reset = QPushButton("🗑️ Tout effacer")
        btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_reset.setStyleSheet(f"background:{ACCENT}; color:{TEXT}; font-weight:bold; border:1px solid {ACCENT}; border-radius:6px; padding:6px 12px;")
        btn_reset.clicked.connect(self._clear_all_history)
        header_row.addWidget(btn_reset)

        hw = QWidget(); hw.setLayout(header_row)
        self.lay_history.addWidget(hw)

        if sess:
            tbl = QTableWidget(len(sess), 6) # <--- On passe à 6 colonnes
            tbl.setHorizontalHeaderLabels(["Date","Mode","Filtre","Questions","Score", "Action"])
            tbl.verticalHeader().setVisible(False)
            tbl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            tbl.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
            tbl.setAlternatingRowColors(True)
            
            # Ajustement propre des colonnes
            hh = tbl.horizontalHeader()
            hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents) # Date
            hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents) # Mode
            hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)          # Filtre
            hh.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents) # Questions
            hh.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents) # Score
            hh.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents) # Action

            for r,s in enumerate(sess):
                tbl.setRowHeight(r, 44)
                
                date_s = s.get("date_debut","")[:16]
                total_q= s.get("total_questions",0); total_c=s.get("total_correct",0)
                pct_s  = f"{round(total_c/total_q*100)}%" if total_q else "—"
                
                # Gestion du statut Pause vs Terminé
                status = s.get("status", "finished")
                status_lbl = "⏸️ En pause" if status == "paused" else "✅ Terminé"
                
                for c,v in enumerate([date_s, status_lbl, s.get("filtre",""), str(total_q), f"{total_c}/{total_q} ({pct_s})"]):
                    tbl.setItem(r,c,QTableWidgetItem(v))

                # --- BOUTONS D'ACTIONS DYNAMIQUES ---
                aw = QWidget(); al = QHBoxLayout(aw); al.setContentsMargins(4,2,4,2); al.setSpacing(6)
                sid = s.get("id")
                
                if status == "paused":
                    btn_resume = QPushButton("▶️ Reprendre")
                    btn_resume.setCursor(Qt.CursorShape.PointingHandCursor)
                    btn_resume.setStyleSheet(f"background:{GREEN}33; color:{GREEN}; font-size:12px; font-weight:bold; border-radius:6px; padding:6px;")
                    btn_resume.clicked.connect(lambda *args, sess=s: self._resume_session(sess))
                    al.addWidget(btn_resume)
                else:
                    btn_retry = QPushButton("🔄 Réessayer")
                    btn_retry.setCursor(Qt.CursorShape.PointingHandCursor)
                    btn_retry.setStyleSheet(f"background:{ACCENT2}33; color:{ACCENT2}; font-size:12px; font-weight:bold; border-radius:6px; padding:6px;")
                    btn_retry.clicked.connect(lambda *args, sess=s: self._retry_session(sess))
                    al.addWidget(btn_retry)
                
                # Le bouton Supprimer
                del_btn = QPushButton("✕")
                del_btn.setFixedSize(30, 30)
                del_btn.setToolTip("Supprimer cette session")
                del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                del_btn.setStyleSheet(f"background:#3a0d0d; color:{RED}; font-size:14px; font-weight:bold; border-radius:6px; padding:0;")
                del_btn.clicked.connect(lambda *args, s_id=sid: self._delete_session(s_id))
                al.addWidget(del_btn)
                
                tbl.setCellWidget(r, 5, aw)

            def _show_detail(row, col, sess=sess):
                if col == 5: return # Ne pas ouvrir le détail si on clique sur la croix !
                sid = sess[row].get("id")
                if sid:
                    dlg = SessionDetailDialog(sid, self)
                    dlg.exec()
                    QTimer.singleShot(50, self.refresh)

            tbl.cellDoubleClicked.connect(_show_detail)
            self.lay_history.addWidget(tbl)
        else:
            empty = QLabel("Aucune session récente enregistrée.")
            empty.setStyleSheet(f"color:{TEXT_DIM}; font-style:italic;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.lay_history.addWidget(empty)
            self.lay_history.addStretch()

    def _delete_session(self, session_id):
        if QMessageBox.question(self, "Supprimer", "Supprimer cette session de l'historique ?",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            db.delete_session(session_id)
            self.refresh()

    def _clear_all_history(self):
        if QMessageBox.question(self, "Tout effacer", 
                                "Êtes-vous sûr de vouloir supprimer TOUT l'historique des sessions ?\nCette action est irréversible.",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            db.clear_all_sessions()
            self.refresh()

    def _resume_session(self, sess):
        cfg_str = sess.get("config") or "{}"
        state_str = sess.get("state") or "{}"
        try:
            cfg = json.loads(cfg_str)
            state = json.loads(state_str)
            if not cfg or not state: raise ValueError
        except Exception:
            QMessageBox.warning(self, "Erreur", "Données de session corrompues ou manquantes.")
            return
        self.request_quiz_action.emit(cfg, state)
        
    def _retry_session(self, sess):
        cfg_str = sess.get("config") or "{}"
        try:
            cfg = json.loads(cfg_str)
            if not cfg: raise ValueError
        except Exception:
            QMessageBox.warning(self, "Erreur", "Configuration introuvable.\n(Ancienne session V1 ?)")
            return
        self.request_quiz_action.emit(cfg, {})

# ══════════════════════════════════════════════════════════════════════════════
# ONGLET IMPORTATION
# ══════════════════════════════════════════════════════════════════════════════

class ImportWidget(QWidget):
    imported = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent); self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(40,30,40,30); root.setSpacing(18)
        root.setAlignment(Qt.AlignmentFlag.AlignTop)
        t = QLabel("📥  Importer des Mots"); t.setObjectName("title"); root.addWidget(t)
        root.addWidget(h_sep())

        info = QLabel(
            "Importez un fichier CSV ou Excel (.xlsx).\n"
            "Colonnes reconnues : kana, kanji, romaji, traduction, famille, sens/exemple\n"
            "(noms flexibles : translation, francais, type, category…)"
        )
        info.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;"); root.addWidget(info)
        root.addWidget(h_sep())

        file_row = QHBoxLayout()
        self.path_lbl = QLineEdit(); self.path_lbl.setPlaceholderText("Aucun fichier sélectionné…")
        self.path_lbl.setReadOnly(True); file_row.addWidget(self.path_lbl)
        btn_b = QPushButton("📁  Parcourir…"); btn_b.clicked.connect(self._browse)
        file_row.addWidget(btn_b); root.addLayout(file_row)

        self.btn_import = accent_btn("⬆  Importer")
        self.btn_import.setEnabled(False)
        self.btn_import.clicked.connect(self._import); root.addWidget(self.btn_import, alignment=Qt.AlignmentFlag.AlignLeft)

        self.result_lbl = QLabel(""); self.result_lbl.setWordWrap(True)
        self.result_lbl.setStyleSheet("font-size:13px;"); root.addWidget(self.result_lbl)
        root.addStretch()

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Ouvrir", str(Path.home()),
            "Fichiers supportés (*.csv *.xlsx *.xls);;CSV (*.csv);;Excel (*.xlsx *.xls)"
        )
        if path: self.path_lbl.setText(path); self.btn_import.setEnabled(True); self.result_lbl.setText("")

    def _import(self):
        path = self.path_lbl.text()
        if not path: return
        self.btn_import.setEnabled(False); self.btn_import.setText("Importation…")
        if path.lower().endswith((".xlsx",".xls")):
            added, skipped, errors = db.import_from_excel(path)
        else:
            added, skipped, errors = db.import_from_csv(path)
        self.btn_import.setEnabled(True); self.btn_import.setText("⬆  Importer")
        if errors:
            self.result_lbl.setText("❌ " + "\n".join(errors))
            self.result_lbl.setStyleSheet(f"color:{RED}; font-size:13px;")
        else:
            self.result_lbl.setText(f"✅  {added} ajouté(s)  •  {skipped} ignoré(s)")
            self.result_lbl.setStyleSheet(f"color:{GREEN}; font-size:13px;")
            if added > 0: self.imported.emit()


# ══════════════════════════════════════════════════════════════════════════════
# ONGLET PARAMÈTRES
# ══════════════════════════════════════════════════════════════════════════════

class SettingsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.s = QSettings("JapaneseApp", "Flashcards"); self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(40,30,40,30); root.setSpacing(18)
        root.setAlignment(Qt.AlignmentFlag.AlignTop)
        t = QLabel("⚙️  Paramètres"); t.setObjectName("title"); root.addWidget(t)
        root.addWidget(h_sep())

        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.Shape.NoFrame)
        inner  = QWidget(); il = QVBoxLayout(inner); il.setSpacing(20)
        scroll.setWidget(inner); root.addWidget(scroll)

        # ── Sons ──────────────────────────────────────────────────────────────
        sfx_box = QGroupBox("🔔  Sons & Effets")
        sl = QFormLayout(sfx_box); sl.setSpacing(12)

        self.sfx_chk = QCheckBox("Activer les sons (ding / buzzer)")
        self.sfx_chk.setChecked(bool(self.s.value("sfx_enabled", True, type=bool)))
        sl.addRow(self.sfx_chk)

        self.sfx_vol = QSlider(Qt.Orientation.Horizontal)
        self.sfx_vol.setRange(0,100); self.sfx_vol.setValue(self.s.value("sfx_volume",70,type=int))
        self.sfx_vol_lbl = QLabel(f"{self.sfx_vol.value()}%")
        self.sfx_vol.valueChanged.connect(lambda v: self.sfx_vol_lbl.setText(f"{v}%"))
        row_sfx = QHBoxLayout(); row_sfx.addWidget(self.sfx_vol); row_sfx.addWidget(self.sfx_vol_lbl)
        vol_w = QWidget(); vol_w.setLayout(row_sfx)
        sl.addRow("Volume SFX :", vol_w)
        il.addWidget(sfx_box)

        # ── TTS ───────────────────────────────────────────────────────────────
        tts_box = QGroupBox("🔊  Synthèse Vocale (TTS)")
        tl = QFormLayout(tts_box); tl.setSpacing(12)
        self.auto_tts_chk = QCheckBox("Lecture automatique après chaque réponse")
        self.auto_tts_chk.setChecked(bool(self.s.value("auto_tts", False, type=bool)))
        tl.addRow(self.auto_tts_chk)
        self.tts_vol = QSlider(Qt.Orientation.Horizontal)
        self.tts_vol.setRange(0,100); self.tts_vol.setValue(self.s.value("tts_volume",80,type=int))
        self.tts_vol_lbl = QLabel(f"{self.tts_vol.value()}%")
        self.tts_vol.valueChanged.connect(lambda v: self.tts_vol_lbl.setText(f"{v}%"))
        row_tts = QHBoxLayout(); row_tts.addWidget(self.tts_vol); row_tts.addWidget(self.tts_vol_lbl)
        tts_vw = QWidget(); tts_vw.setLayout(row_tts)
        tl.addRow("Volume TTS :", tts_vw)
        il.addWidget(tts_box)

        # ── Timer ─────────────────────────────────────────────────────────────
        tmr_box = QGroupBox("⏱️  Timer")
        tm = QFormLayout(tmr_box); tm.setSpacing(12)
        self.timer_chk = QCheckBox("Activer le timer (compte à rebours)")
        self.timer_chk.setChecked(bool(self.s.value("timer_enabled", False, type=bool)))
        tm.addRow(self.timer_chk)
        self.timer_sp = QSpinBox(); self.timer_sp.setRange(3,60); self.timer_sp.setValue(self.s.value("timer_seconds",10,type=int))
        self.timer_sp.setSuffix(" secondes")
        tm.addRow("Durée :", self.timer_sp)
        il.addWidget(tmr_box)

        # ── Quiz direction ────────────────────────────────────────────────────
        dir_box = QGroupBox("🔄  Mode Inverse (FR → JP)")
        dl = QFormLayout(dir_box)
        self.rev_cb = QComboBox()
        self.rev_cb.addItems(["Kana uniquement","Romaji uniquement","Kana + Romaji"])
        self.rev_cb.setCurrentIndex(self.s.value("reverse_display", 0, type=int))
        dl.addRow("Affichage des réponses :", self.rev_cb)
        il.addWidget(dir_box)

        # ── Sauvegarde ────────────────────────────────────────────────────────
        btn_save = accent_btn("💾  Sauvegarder", GREEN)
        btn_save.clicked.connect(self._save)
        il.addWidget(btn_save, alignment=Qt.AlignmentFlag.AlignLeft)
        self.save_lbl = QLabel(""); self.save_lbl.setStyleSheet(f"color:{GREEN}; font-size:13px;")
        il.addWidget(self.save_lbl)
        il.addStretch()

    def _save(self):
        self.s.setValue("sfx_enabled",  self.sfx_chk.isChecked())
        self.s.setValue("sfx_volume",   self.sfx_vol.value())
        self.s.setValue("auto_tts",     self.auto_tts_chk.isChecked())
        self.s.setValue("tts_volume",   self.tts_vol.value())
        self.s.setValue("timer_enabled",self.timer_chk.isChecked())
        self.s.setValue("timer_seconds",self.timer_sp.value())
        self.s.setValue("reverse_display", self.rev_cb.currentIndex())
        self.s.sync()
        self.save_lbl.setText("✅  Paramètres sauvegardés !")
        QTimer.singleShot(3000, lambda: self.save_lbl.setText(""))


# ══════════════════════════════════════════════════════════════════════════════
# FENÊTRE PRINCIPALE
# ══════════════════════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gaku  —  V2")
        ico_path = Path(__file__).parent / "img assets" / "GakuLogo.ico"
        png_path = Path(__file__).parent / "img assets" / "GakuLogo.png"
        if ico_path.exists():
            self.setWindowIcon(QIcon(str(ico_path)))
        elif png_path.exists():
            self.setWindowIcon(QIcon(str(png_path)))
        self.setMinimumSize(1100, 700); self.resize(1200, 840)
        self._build()

    def _build(self):
        central = QWidget(); self.setCentralWidget(central)

        # ── Layout racine : sidebar + contenu (aucune gap header/tabs) ────────
        root = QHBoxLayout(central)
        root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # Sidebar
        self.sidebar = SideBar()
        self.sidebar.page_changed.connect(self._on_page)
        root.addWidget(self.sidebar)

        # Zone de contenu
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background:transparent;")
        root.addWidget(self.stack)

        # Pages
        self.quiz_w     = QuizWidget()
        self.kana_w     = KanaQuizWidget()
        self.kanji_w    = KanjiWidget()
        self.cards_w    = CardsWidget()
        self.stats_w    = StatsWidget()
        self.stats_w.request_quiz_action.connect(self._handle_quiz_action)
        self.import_w   = ImportWidget()
        self.settings_w = SettingsWidget()

        for w in [self.quiz_w, self.kana_w, self.kanji_w, self.cards_w,
                  self.stats_w, self.import_w, self.settings_w]:
            self.stack.addWidget(w)

        self.import_w.imported.connect(self._on_import)

        # Sélectionner Quiz par défaut
        self.sidebar.select(0)

    def _on_page(self, idx: int):
        self.stack.setCurrentIndex(idx)
        # Refresh si nécessaire
        pages = [self.quiz_w, self.kana_w, self.kanji_w, self.cards_w,
                 self.stats_w, self.import_w, self.settings_w]
        w = pages[idx]
        if w is self.cards_w:   self.cards_w.refresh()
        elif w is self.stats_w: self.stats_w.refresh()
        elif w is self.quiz_w:  self.quiz_w.refresh()

    def _handle_quiz_action(self, cfg: dict, state: dict):
        self.sidebar.select(0)
        self.quiz_w._start(cfg, state)

    def _on_import(self):
        self.quiz_w.refresh(); self.cards_w.refresh(); self.stats_w.refresh()


# ══════════════════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE
# ══════════════════════════════════════════════════════════════════════════════

def main():
    db.init_db()

    # ── Forcer l'icône dans la barre des tâches (Windows) ──
    import ctypes
    try:
        # On donne un "ID" unique à notre application
        myappid = 'gaku.japanese.flashcards.v2' 
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
    except Exception:
        pass # Ignore si on n'est pas sur Windows
    # ───────────────────────────────────────────────────────

    app = QApplication(sys.argv)
    logo_path = Path(__file__).parent / "img assets" / "GakuLogo.png"
    if logo_path.exists():
        app.setWindowIcon(QIcon(str(logo_path)))
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)

    # Initialiser pygame en amont pour les SFX
    try:
        import pygame
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.mixer.init()
    except Exception:
        pass

    # Police japonaise
    for fam in ["Noto Sans JP","Yu Gothic","Meiryo","MS Gothic","Arial Unicode MS"]:
        f = QFont(fam)
        if f.exactMatch():
            app.setFont(f); break

    win = MainWindow(); win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()