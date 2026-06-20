"""
main.py — Gaku V3 — Japanese Flashcards
Stack : Python 3.10+ | PyQt6 | SQLite | pygame
V3 Features: Profiles, Decks, Anki mode, Numbers, Grammar, Custom dialogs, Library
All V2 features fully preserved.
"""
import os, sys, io, struct, math, json, random
from PyQt6.QtGui import QShortcut, QKeySequence
from pathlib import Path
from datetime import datetime, timedelta
from urllib import request as urllib_request
from PyQt6.QtCore import QPropertyAnimation

from PyQt6.QtCore  import (Qt, QThread, pyqtSignal, QTimer,
                            QPropertyAnimation, QEasingCurve, QSettings,
                            QPoint, QRect, QSize)
from PyQt6.QtGui   import (QColor, QFont, QPainter, QPen, QBrush,
                            QLinearGradient, QIcon, QPixmap)
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QFormLayout, QLabel, QPushButton, QComboBox, QSpinBox,
    QLineEdit, QCheckBox, QTextEdit, QTableWidget, QTableWidgetItem,
    QTabWidget, QProgressBar, QFileDialog, QMessageBox, QStackedWidget,
    QFrame, QScrollArea, QHeaderView, QSizePolicy, QAbstractItemView,
    QDialog, QDialogButtonBox, QSlider, QGroupBox, QGraphicsOpacityEffect,
    QListWidget, QListWidgetItem, QToolTip, 
)

import database as db
import kana_data as kd
import number_data as nd
import grammar_data as gd
import phrase_generator as pg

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

/* ── Fix critique : labels transparents ── */
QLabel {{ background:transparent; }}

/* ── Sous-onglets internes ── */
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

/* ── GroupBox ── */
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

/* ── ListWidget ── */
QListWidget {{ background:{BG2}; border:1px solid #252540; border-radius:8px; outline:0; }}
QListWidget::item {{ padding:10px; border-radius:6px; }}
QListWidget::item:selected {{ background:{ACCENT}22; color:{ACCENT}; }}
QListWidget::item:hover {{ background:#1a1a30; }}
"""

BTN_ANS = f"""
    QPushButton {{
        background:{BG2}; color:{TEXT}; border:2px solid #2a2a4a;
        border-radius:12px; padding:14px 16px; font-size:18px; text-align:center;
    }}
    QPushButton:hover {{ border-color:{ACCENT2}; background:#161632; }}
    QPushButton:disabled {{ background:{BG2}; color:{TEXT}; }}
"""
BTN_ANS_OK = f"""
    QPushButton {{
        background:#0d3320; border:2px solid {GREEN};
        border-radius:12px; padding:14px 16px; font-size:18px; text-align:center; color:#81c784;
    }}
"""
BTN_ANS_FAIL = f"""
    QPushButton {{
        background:#3a0d0d; border:2px solid {RED};
        border-radius:12px; padding:14px 16px; font-size:18px; text-align:center; color:#ef9a9a;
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

def simple_kana_to_romaji(kana_str: str) -> str:
    """Convertit une chaîne de kana en romaji de façon basique à l'aide de kana_data.py."""
    if not kana_str or kana_str == "—":
        return "—"
    
    if not hasattr(simple_kana_to_romaji, "_mapping"):
        mapping = {}
        for group in kd.HIRAGANA.values():
            for kana, romaji in group:
                mapping[kana] = romaji
        for group in kd.KATAKANA.values():
            for kana, romaji in group:
                mapping[kana] = romaji
        simple_kana_to_romaji._mapping = mapping
        
    res = ""
    i = 0
    while i < len(kana_str):
        if i + 1 < len(kana_str) and kana_str[i:i+2] in simple_kana_to_romaji._mapping:
            res += simple_kana_to_romaji._mapping[kana_str[i:i+2]]
            i += 2
        # Sinon les caractères simples
        elif kana_str[i] in simple_kana_to_romaji._mapping:
            res += simple_kana_to_romaji._mapping[kana_str[i]]
            i += 1
        elif kana_str[i] == "、":
            res += ", "
            i += 1
        else:
            res += kana_str[i]
            i += 1
    return res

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
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setStyleSheet(f"""
        QPushButton {{
            background:{color}; color:#fff; font-size:15px; font-weight:bold;
            /* On réduit un peu le padding pour compenser la taille de la bordure */
            padding:9px 30px; border-radius:9px; border: 2px solid {color};
        }}
        QPushButton:hover {{
            background: transparent; color:{color};
        }}
        QPushButton:disabled {{
            background:#252540; color:{TEXT_DIM}; border: 2px solid #252540;
        }}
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
# CUSTOM DIALOGS (V3 — remplace QMessageBox)
# ══════════════════════════════════════════════════════════════════════════════

class GakuDialog(QDialog):
    """Modale stylisée qui remplace QMessageBox natif."""
    def __init__(self, title, message, buttons=None, parent=None, icon="ℹ️"):
        super().__init__(parent)
        self.setWindowTitle(title); self.setModal(True); self.setMinimumWidth(420)
        self.setStyleSheet(f"""
            QDialog {{ background:{BG2}; border:1px solid #252540; border-radius:16px; }}
        """)
        lay = QVBoxLayout(self); lay.setSpacing(18); lay.setContentsMargins(32,26,32,26)

        header = QLabel(f"{icon}  {title}")
        header.setStyleSheet(f"font-size:20px; font-weight:bold; color:{ACCENT};")
        lay.addWidget(header)

        msg = QLabel(message)
        msg.setWordWrap(True)
        msg.setStyleSheet("font-size:14px; line-height:1.5;")
        lay.addWidget(msg)

        btn_row = QHBoxLayout(); btn_row.addStretch()
        self._result = False

        if buttons == "yesno":
            no_btn = QPushButton("  Non  ")
            no_btn.setStyleSheet(f"background:{BG3}; padding:10px 28px; border-radius:8px; font-size:14px;")
            no_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            no_btn.clicked.connect(self.reject)
            btn_row.addWidget(no_btn)

            yes_btn = accent_btn("  Oui  ", GREEN)
            yes_btn.clicked.connect(self._yes)
            btn_row.addWidget(yes_btn)
        else:
            ok_btn = accent_btn("  OK  ", ACCENT2)
            ok_btn.clicked.connect(self.accept)
            btn_row.addWidget(ok_btn)

        lay.addLayout(btn_row)

    def _yes(self):
        self._result = True; self.accept()

    @staticmethod
    def info(parent, title, msg):
        d = GakuDialog(title, msg, parent=parent, icon="✅"); d.exec()

    @staticmethod
    def warn(parent, title, msg):
        d = GakuDialog(title, msg, parent=parent, icon="⚠️"); d.exec()

    @staticmethod
    def ask(parent, title, msg) -> bool:
        d = GakuDialog(title, msg, "yesno", parent, "❓"); d.exec(); return d._result
    
class Toast(QWidget):
    """Petite notification flottante auto-disparaissante."""
    def __init__(self, text, parent, color=None, duration=2200):
        super().__init__(parent)
        color = color or GREEN
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(18, 12, 18, 12)
        lbl = QLabel(text)
        lbl.setStyleSheet(f"color:#fff; font-size:13px; font-weight:bold;")
        lay.addWidget(lbl)
        self.setStyleSheet(f"background:{color}; border-radius:10px;")

        self.adjustSize()
        self._position(parent)
        self.show()

        self._opacity = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._opacity)
        self._anim = QPropertyAnimation(self._opacity, b"opacity")
        self._anim.setDuration(400)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.start()

        QTimer.singleShot(duration, self._fade_out)

    def _position(self, parent):
        if parent:
            top_level = parent.window()
            x = top_level.x() + top_level.width() - self.width() - 30
            y = top_level.y() + top_level.height() - self.height() - 50
            self.move(x, y)

    def _fade_out(self):
        anim = QPropertyAnimation(self._opacity, b"opacity")
        anim.setDuration(400)
        anim.setStartValue(1.0)
        anim.setEndValue(0.0)
        anim.finished.connect(self.close)
        anim.start()
        self._anim2 = anim  # garder une référence pour éviter le garbage collect

    @staticmethod
    def show_toast(parent, text, color=None):
        Toast(text, parent, color)

def confirm_if_similar(parent, deck_id, kana="", kanji="", romaji="", traduction="", exclude_id=None):
    """
    Vérifie les doublons potentiels dans le deck cible.
    Retourne True si l'ajout/transfert peut continuer, False sinon.
    """
    matches = db.find_similar_words(deck_id, kana, kanji, romaji, traduction)
    if exclude_id is not None:
        matches = [m for m in matches if m["id"] != exclude_id]
    if not matches:
        return True

    names = ", ".join(f"« {m['kana']}{' / ' + m['kanji'] if m['kanji'] else ''} ({m['traduction']}) »" for m in matches[:3])
    extra = f" (+{len(matches)-3} autre(s))" if len(matches) > 3 else ""
    return GakuDialog.ask(
        parent, "Mot similaire détecté",
        f"Un mot ressemblant existe déjà dans ce deck :\n{names}{extra}\n\nVoulez-vous vraiment l'ajouter ?"
    )

class InputDialog(QDialog):
    """Dialogue de saisie stylisé."""
    def __init__(self, title, label, default="", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title); self.setModal(True); self.setMinimumWidth(400)
        self.setStyleSheet(f"QDialog {{ background:{BG2}; border:1px solid #252540; border-radius:16px; }}")
        lay = QVBoxLayout(self); lay.setSpacing(14); lay.setContentsMargins(28,22,28,22)

        lbl = QLabel(label)
        lbl.setStyleSheet("font-size:15px; font-weight:bold;")
        lay.addWidget(lbl)

        self.input = QLineEdit(default)
        self.input.setMinimumWidth(320)
        self.input.setStyleSheet("font-size:16px; padding:10px;")
        lay.addWidget(self.input)

        row = QHBoxLayout(); row.addStretch()
        cancel = QPushButton("  Annuler  ")
        cancel.setStyleSheet(f"background:{BG3}; padding:10px 24px; border-radius:8px;")
        cancel.clicked.connect(self.reject)
        row.addWidget(cancel)
        ok = accent_btn("  OK  ", ACCENT2)
        ok.clicked.connect(self._ok)
        row.addWidget(ok)
        lay.addLayout(row)
        self.input.returnPressed.connect(self._ok)

    def _ok(self):
        if self.input.text().strip(): self.accept()

    def value(self): return self.input.text().strip()


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR NAVIGATION (V3 : 9 onglets)
# ══════════════════════════════════════════════════════════════════════════════

_NAV_ITEMS = [
    ("🎯", "QUIZ"),
    ("🔤", "KANA"),
    ("🈯", "KANJI"),
    ("📦", "DECKS"),
    ("📚", "COURS"),
    ("📊", "STATS"),
    ("📥", "IMPORT"),
    ("⚙️", "RÉGLAGES"),
]

class SideBar(QWidget):
    page_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(115)
        self._btns: list[QPushButton] = []
        self._current = -1
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 12)
        lay.setSpacing(0)

        # ── Logo ──
        logo_w = QWidget()
        logo_w.setFixedHeight(100)
        logo_w.setStyleSheet("background:transparent;")
        ll = QVBoxLayout(logo_w); ll.setContentsMargins(0,12,0,8)

        logo_path = Path(__file__).parent / "img assets" / "GakuLogo.png"
        logo_lbl  = QLabel()
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if logo_path.exists():
            pix = QPixmap(str(logo_path)).scaled(
                85, 85, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            logo_lbl.setPixmap(pix)
        else:
            logo_lbl.setText("学")
            logo_lbl.setStyleSheet(f"font-size:60px; color:{ACCENT}; font-weight:bold;")
        ll.addWidget(logo_lbl)
        lay.addWidget(logo_w)

        # ── Separator ──
        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background:#1e1e38; max-height:1px; margin:0 18px;")
        lay.addSpacing(8)
        lay.addWidget(sep)
        lay.addSpacing(8)

        # ── Nav buttons ──
        for i, (icon, label) in enumerate(_NAV_ITEMS):
            btn = QPushButton()
            btn.setObjectName("nav_btn")
            # --- MODIF ICI : On permet au bouton de s'étirer verticalement ---
            btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setToolTip(label)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, idx=i: self.select(idx))

            il = QVBoxLayout(btn)
            il.setContentsMargins(0, 4, 0, 4)
            il.setSpacing(2)
            # --- MODIF ICI : On centre le contenu pour qu'il reste au milieu du bouton ---
            il.setAlignment(Qt.AlignmentFlag.AlignCenter)

            icon_lbl = QLabel(icon)
            icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            il.addWidget(icon_lbl)

            txt_lbl = QLabel(label)
            txt_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            txt_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            il.addWidget(txt_lbl)

            self._btns.append(btn)
            lay.addWidget(btn)
            lay.addSpacing(2)

        # --- MODIF ICI : On a supprimé le lay.addStretch() qui tassait tout vers le haut ---

        # ── Version ──
        ver = QLabel("V3")
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ver.setStyleSheet(f"font-size:11px; color:#2a2a4a; background:transparent;")
        lay.addWidget(ver)

    def select(self, idx: int):
        if idx == self._current:
            return
        for i, btn in enumerate(self._btns):
            active = (i == idx)
            btn.setChecked(active)

            icon_lbl = btn.layout().itemAt(0).widget()
            txt_lbl  = btn.layout().itemAt(1).widget()

            if active:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background:{TEXT_DIM}90; border:none; border-radius:14px;
                    }}
                """)
                icon_lbl.setStyleSheet(f"font-size:32px; color:{ACCENT}; background:transparent;")
                # --- MODIF ICI : Police passée à 13px ---
                txt_lbl.setStyleSheet(f"font-size:13px; font-weight:bold; color:{ACCENT}; background:transparent;")
            else:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background:transparent; border:none; border-radius:14px;
                    }}
                    QPushButton:hover {{ background:#252540; }}
                """)
                icon_lbl.setStyleSheet(f"font-size:28px; color:{TEXT_DIM}; background:transparent;")
                # --- MODIF ICI : Police passée à 13px ---
                txt_lbl.setStyleSheet(f"font-size:13px; color:{TEXT}; font-weight:bold; background:transparent;")

        self._current = idx
        self.page_changed.emit(idx)


# ══════════════════════════════════════════════════════════════════════════════
# SFX (Sons via fichiers audio — identique V2)
# ══════════════════════════════════════════════════════════════════════════════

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
    if not _init_pygame():
        return
    try:
        import pygame
        if name not in _sfx_cache:
            assets_dir = Path(__file__).parent / "sound assets"
            file_path = assets_dir / f"{name}.wav"
            if file_path.exists():
                _sfx_cache[name] = pygame.mixer.Sound(str(file_path))
            else:
                _sfx_cache[name] = None
                return
        snd = _sfx_cache[name]
        if snd:
            snd.set_volume(min(1.0, volume))
            snd.play()
    except Exception as e:
        print(f"Erreur SFX {name} : {e}")


# ══════════════════════════════════════════════════════════════════════════════
# TTS THREAD (identique V2)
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
    return QSettings("Gaku", "V3")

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
# PROFILE SELECTOR (V3 — nouvel écran de sélection de profil)
# ══════════════════════════════════════════════════════════════════════════════

class ProfileSelector(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Gaku — Choisir un profil")
        self.setMinimumSize(520, 440)
        self.setModal(True)
        self.selected_id = None
        self.setStyleSheet(f"QDialog {{ background:{BG}; }}")

        lay = QVBoxLayout(self); lay.setSpacing(18); lay.setContentsMargins(40,30,40,30)

        # Logo
        logo_path = Path(__file__).parent / "img assets" / "GakuLogo.png"
        logo = QLabel()
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if logo_path.exists():
            logo.setPixmap(QPixmap(str(logo_path)).scaled(80,80,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
        else:
            logo.setText("学"); logo.setStyleSheet(f"font-size:64px; color:{ACCENT}; font-weight:bold;")
        lay.addWidget(logo)

        t = QLabel("Gaku V3 — Sélectionner un profil")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        t.setStyleSheet(f"font-size:18px; color:{TEXT}; font-weight:bold;")
        lay.addWidget(t)
        lay.addWidget(h_sep())

        self.profile_list = QListWidget()
        self.profile_list.setMinimumHeight(160)
        self.profile_list.doubleClicked.connect(self._select)
        lay.addWidget(self.profile_list)

        row = QHBoxLayout()
        btn_new = accent_btn("＋ Nouveau profil", ACCENT2)
        btn_new.clicked.connect(self._new_profile)
        btn_del = QPushButton("🗑  Supprimer")
        btn_del.setStyleSheet(f"background:{BG3}; padding:10px 20px; border-radius:8px;")
        btn_del.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_del.clicked.connect(self._del_profile)
        self.btn_go = accent_btn("▶  Commencer")
        self.btn_go.clicked.connect(self._select)
        self.btn_go.setEnabled(False)

        row.addWidget(btn_new); row.addWidget(btn_del); row.addStretch(); row.addWidget(self.btn_go)
        lay.addLayout(row)

        self._refresh()
        self.profile_list.currentRowChanged.connect(lambda: self.btn_go.setEnabled(True))

    def _refresh(self):
        self.profile_list.clear()
        for p in db.get_profiles():
            item = QListWidgetItem(f"  {p.get('avatar','🎓')}  {p['name']}")
            item.setData(Qt.ItemDataRole.UserRole, p["id"])
            item.setSizeHint(QSize(0, 52))
            self.profile_list.addItem(item)

    def _new_profile(self):
        d = InputDialog("Nouveau profil", "Nom du profil :", parent=self)
        if d.exec() == QDialog.DialogCode.Accepted:
            try:
                db.create_profile(d.value()); self._refresh()
            except:
                GakuDialog.warn(self, "Erreur", "Ce nom existe déjà.")

    def _del_profile(self):
        item = self.profile_list.currentItem()
        if not item: return
        if GakuDialog.ask(self, "Supprimer ?", f"Supprimer le profil « {item.text().strip()} » et toutes ses données ?"):
            db.delete_profile(item.data(Qt.ItemDataRole.UserRole))
            self._refresh()

    def _select(self):
        item = self.profile_list.currentItem()
        if not item: return
        self.selected_id = item.data(Qt.ItemDataRole.UserRole)
        self.accept()


# ══════════════════════════════════════════════════════════════════════════════
# QUIZ : CONFIGURATION (V2 + deck selector V3)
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
        t.setStyleSheet(f"font-size:28px; font-weight:bold; color:{ACCENT}; background:transparent;")
        root.addWidget(t); root.addWidget(h_sep())

        card = card_frame()
        cl   = QGridLayout(card); cl.setSpacing(18); cl.setContentsMargins(40,40,40,40)

        def row(label, widget, r):
            lb = QLabel(label)
            lb.setStyleSheet(f"color:{TEXT_DIM}; font-size:16px; font-weight:bold;")
            widget.setStyleSheet("font-size:16px; padding:10px;")
            cl.addWidget(lb, r, 0); cl.addWidget(widget, r, 1)

        # V3 : Deck selector
        self.deck_cb = QComboBox(); self.deck_cb.setMinimumWidth(260)
        self.deck_cb.currentIndexChanged.connect(self._on_deck_change)

        self.famille_cb = QComboBox(); self.famille_cb.setMinimumWidth(260)
        self.mode_cb    = QComboBox()
        self.mode_cb.addItems(["🧠 Smart SRS","🎲 Aléatoire","💀 Mort Subite","🃏 Mode Anki","📝 Mode Phrase"])
        self.size_sp    = QSpinBox()
        self.size_sp.setRange(5,500); self.size_sp.setValue(20); self.size_sp.setSingleStep(5)
        self.dir_cb     = QComboBox()
        self.dir_cb.addItems(["🇯🇵 → 🇫🇷  Japonais → Français",
                               "🇫🇷 → 🇯🇵  Français → Japonais",
                               "🔀  Aléatoire (Mixte)"])
        self.input_cb   = QComboBox()
        self.input_cb.addItems(["✅  QCM (4 choix)","✏️  Écriture libre"])

        self.focus_chk  = QCheckBox("Réviser uniquement les mots ⭐ Focus")
        self.focus_chk.setStyleSheet("font-size:16px; font-weight:bold;")

        row("Deck :",            self.deck_cb,    0)
        row("Famille / Type :", self.famille_cb, 1)
        row("Mode :",            self.mode_cb,   2)
        row("Nombre de mots :",  self.size_sp,   3)
        row("Direction :",       self.dir_cb,    4)
        row("Saisie :",          self.input_cb,  5)
        cl.addWidget(self.focus_chk, 6, 0, 1, 2)
        root.addWidget(card)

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
        self.info_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:15px;")
        self.info_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.info_lbl)
        
        self.mode_desc_lbl = QLabel("")
        self.mode_desc_lbl.setStyleSheet(f"color:{ACCENT2}; font-size:14px; font-style:italic; margin-top: 10px;")
        self.mode_desc_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mode_desc_lbl.setWordWrap(True)
        root.addWidget(self.mode_desc_lbl)
        
        self.mode_cb.currentIndexChanged.connect(self._update_mode_desc)

        self._update_info()
        self.refresh_familles()
        self._update_mode_desc()
    
    def _update_mode_desc(self):
        """Met à jour le texte explicatif en fonction du mode choisi."""
        mode = self.mode_cb.currentText()
        
        if "Smart SRS" in mode:
            self.mode_desc_lbl.setText("💡 Smart SRS : Fait ressortir en priorité les cartes selon votre niveau de maîtrise pour une mémorisation optimale au fil du temps.")
            self.mode_desc_lbl.setVisible(True)
        elif "Aléatoire" in mode:
            self.mode_desc_lbl.setText("🎲 Aléatoire : Mélange et tire les cartes complètement au hasard dans le deck sélectionné.")
            self.mode_desc_lbl.setVisible(True)
        elif "Mort Subite" in mode:
            self.mode_desc_lbl.setText("💀 Mort Subite : La moindre erreur termine immédiatement la session ! Parfait pour tester vos réflexes.")
            self.mode_desc_lbl.setVisible(True)
        elif "Anki" in mode:
            self.mode_desc_lbl.setText("🔄 Mode Anki : Auto-évaluation. Révélez la traduction vous-même et notez votre difficulté de mémorisation.")
            self.mode_desc_lbl.setVisible(True)
        elif "Phrase" in mode:
            self.mode_desc_lbl.setText("📝 Mode Phrase : Une phrase japonaise est générée avec un mot manquant. Devinez le mot d'après le contexte ! (IA Gemini)")
            self.mode_desc_lbl.setVisible(True)
        else:
            self.mode_desc_lbl.setVisible(False)

    def refresh_familles(self):
        self.deck_cb.blockSignals(True)
        self.deck_cb.clear()
        self.deck_cb.addItem("📦 Tous les decks", None)
        for d in db.get_decks():
            self.deck_cb.addItem(f"  {d['name']} ({d['card_count']})", d["id"])
        self.deck_cb.blockSignals(False)
        self._on_deck_change()

    def _on_deck_change(self):
        did = self.deck_cb.currentData()
        db.set_active_deck(did)
        self.famille_cb.clear()
        self.famille_cb.addItem("✨ Tous les mots")
        for f in db.get_familles(did):
            self.famille_cb.addItem(f)
        self._update_info()

    def _update_info(self):
        did = self.deck_cb.currentData()
        total = db.count_words(did)
        due   = db.get_stats(did).get("due_today", 0)
        self.info_lbl.setText(f"{total} mots en base  •  {due} cartes à réviser aujourd'hui")

    def _emit(self):
        t       = self.famille_cb.currentText()
        famille = None if t.startswith("✨") else t
        modes   = {0:"smart", 1:"random", 2:"infini", 3:"anki", 4:"phrase"}
        did     = self.deck_cb.currentData()
        self.start_quiz.emit({
            "deck_id":    did,
            "famille":    famille,
            "mode":       modes[self.mode_cb.currentIndex()],
            "size":       self.size_sp.value(),
            "dir_mode":   self.dir_cb.currentIndex(),
            "write_mode": self.input_cb.currentIndex() == 1,
            "focus_only": self.focus_chk.isChecked(),
        })


# ══════════════════════════════════════════════════════════════════════════════
# ANKI SESSION (V3 — nouveau mode)
# ══════════════════════════════════════════════════════════════════════════════

class AnkiSessionWidget(QWidget):
    session_ended = pyqtSignal(dict)

    def __init__(self, config: dict, parent=None):
        super().__init__(parent)
        self.config = config
        self.words  = []
        self.cur    = 0
        self.revealed = False
        self._tts   = None
        self._build()
        self._load()

    def _build(self):
        root = QVBoxLayout(self)
        root.setSpacing(12); root.setContentsMargins(20,14,20,14)

        # Top bar
        top = QHBoxLayout()
        quit_btn = QPushButton("✕ Quitter"); quit_btn.setFixedWidth(110)
        quit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        quit_btn.setStyleSheet(f"""
            QPushButton {{ background:transparent; color:{ACCENT}; border:2px solid #3a0d0d; border-radius:8px; font-weight:bold; }}
            QPushButton:hover {{ background:{ACCENT}; color:#fff; border:2px solid {ACCENT}; }}
        """)
        quit_btn.clicked.connect(self._end)
        top.addWidget(quit_btn)

        self.progress = QProgressBar(); self.progress.setFixedHeight(18)
        top.addWidget(self.progress)

        self.idx_lbl = QLabel("")
        self.idx_lbl.setStyleSheet("font-size:14px; font-weight:bold;")
        self.idx_lbl.setFixedWidth(100)
        self.idx_lbl.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)
        top.addWidget(self.idx_lbl)
        root.addLayout(top)

        # Card
        self.card = card_frame()
        self.card.setMinimumHeight(300)
        cl = QVBoxLayout(self.card)
        cl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.setSpacing(10)

        self.famille_lbl = QLabel("")
        self.famille_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.famille_lbl.setStyleSheet(f"font-size:11px; color:{ACCENT}; font-weight:bold; letter-spacing:2px;")
        cl.addWidget(self.famille_lbl)

        self.main_lbl = QLabel("")
        self.main_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_lbl.setStyleSheet("font-size:62px; font-weight:bold; color:#fff;")
        self.main_lbl.setWordWrap(True)
        cl.addWidget(self.main_lbl)

        self.sub_lbl = QLabel("")
        self.sub_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sub_lbl.setStyleSheet(f"font-size:24px; color:#a0a0c8;")
        cl.addWidget(self.sub_lbl)

        self.romaji_lbl = QLabel("")
        self.romaji_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.romaji_lbl.setStyleSheet(f"font-size:18px; color:{TEXT_DIM}; font-style:italic;")
        cl.addWidget(self.romaji_lbl)

        # Revealed answer
        self.reveal_lbl = QLabel("")
        self.reveal_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.reveal_lbl.setStyleSheet(f"font-size:26px; color:{ACCENT2}; font-weight:bold;")
        self.reveal_lbl.setWordWrap(True)
        self.reveal_lbl.setVisible(False)
        cl.addWidget(self.reveal_lbl)

        # TTS
        tts_btn = QPushButton("🔊")
        tts_btn.setFixedSize(54, 54)
        tts_btn.setStyleSheet(f"font-size:28px; background:{BG3}; border:1px solid #2a2a4a; border-radius:12px;")
        tts_btn.setToolTip("Écouter (gTTS)")
        tts_btn.clicked.connect(self._play_tts)
        cl.addWidget(tts_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        root.addWidget(self.card)

        # Flip button
        self.flip_btn = accent_btn("🔄  Retourner la carte", ACCENT2)
        self.flip_btn.setFixedHeight(52)
        self.flip_btn.clicked.connect(self._flip)
        root.addWidget(self.flip_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # Rating buttons
        self.rate_w = QWidget()
        self.rate_w.setVisible(False)
        rl = QHBoxLayout(self.rate_w)
        rl.setSpacing(14)

        for delta, label, color, emoji in [
            (-1, "Difficile", RED, "😰"),
            (0,  "Correct",   ORANGE, "🤔"),
            (1,  "Facile",    GREEN, "😄"),
        ]:
            b = QPushButton(f"{emoji}  {label}")
            b.setFixedHeight(52)
            b.setMinimumWidth(140)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet(f"""
                QPushButton {{
                    background:{color}33; color:{color}; font-size:16px; font-weight:bold;
                    border:2px solid {color}; border-radius:10px; padding:0 24px;
                }}
                QPushButton:hover {{ background:{color}; color:#fff; }}
            """)
            b.clicked.connect(lambda _, d=delta: self._rate(d))
            rl.addWidget(b)

        root.addWidget(self.rate_w)

        self.feedback = QLabel("")
        self.feedback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.feedback.setFixedHeight(26)
        root.addWidget(self.feedback)

    def _load(self):
        cfg = self.config
        self.words = list(db.get_words_for_session(
            cfg.get("famille"), cfg["size"], "random",
            cfg.get("focus_only", False), cfg.get("deck_id")
        ))
        random.shuffle(self.words)
        if not self.words:
            GakuDialog.warn(self, "Aucun mot", "Pas de cartes disponibles pour ces paramètres.")
            self.session_ended.emit({"total":0, "correct":0, "pct":0, "paused":False})
            return
        self._show()

    def _show(self):
        if self.cur >= len(self.words):
            self._end(); return

        self.revealed = False
        w = self.words[self.cur]
        self.famille_lbl.setText((w.get("famille", "") or "").upper())
        self.main_lbl.setText(w["kana"] or "")
        self.sub_lbl.setText(w.get("kanji", "") or "")
        self.romaji_lbl.setText(w.get("romaji", "") or "")
        self.reveal_lbl.setVisible(False)
        self.flip_btn.setVisible(True)
        self.rate_w.setVisible(False)
        self.feedback.setText("")

        self.progress.setRange(0, len(self.words))
        self.progress.setValue(self.cur)
        self.progress.setFormat(f"  {self.cur} / {len(self.words)}")
        self.idx_lbl.setText(f"{self.cur+1}/{len(self.words)}")

        self._fade = FadeAnim(self.card, 400, 0.0, 1.0)

    def _flip(self):
        if self.revealed: return
        self.revealed = True
        w = self.words[self.cur]
        self.reveal_lbl.setText(w["traduction"])
        self.reveal_lbl.setVisible(True)
        self.flip_btn.setVisible(False)
        self.rate_w.setVisible(True)
        
        if auto_tts():
            QTimer.singleShot(300, self._play_tts)

    def _rate(self, delta):
        w = self.words[self.cur]
        db.update_srs_anki(w["id"], delta)
        old = w["niveau_maitrise"]
        new = max(0, min(old + delta, 5))
        labels = {-1: "😰 Difficile (-1)", 0: "🤔 Correct (+0)", 1: "😄 Facile (+1)"}
        colors = {-1: RED, 0: ORANGE, 1: GREEN}
        self.feedback.setText(f"{labels[delta]}  —  Niveau {old} → {new}")
        self.feedback.setStyleSheet(f"font-size:13px; color:{colors[delta]};")
        if sfx_enabled():
            play_sfx("correct" if delta >= 0 else "wrong", sfx_vol())
        self.cur += 1
        QTimer.singleShot(800, self._show)

    def _play_tts(self):
        if self.cur >= len(self.words): return
        text = self.words[self.cur]["kana"] or ""
        if not text or (self._tts and self._tts.isRunning()): return
        self._tts = TTSThread(text, tts_vol())
        self._tts.start()

    def _end(self):
        GakuDialog.info(self, "Session Anki terminée",
            f"🃏  Vous avez révisé {self.cur} carte(s).")
        self.session_ended.emit({"total":self.cur, "correct":self.cur, "pct":100, "paused":False})


# ══════════════════════════════════════════════════════════════════════════════
# PHRASE SESSION (V3 — Mode Phrase : deviner un mot dans une phrase contexte)
# ══════════════════════════════════════════════════════════════════════════════

class PhraseSessionWidget(QWidget):
    session_ended = pyqtSignal(dict)

    def __init__(self, config: dict, parent=None):
        super().__init__(parent)
        self.config = config
        self.words = []
        self.cur = 0
        self.correct = 0
        self.answered = False
        self.session_id = None
        self._gen_thread = None
        self._tts_thread = None
        self._current_phrase = None
        self._prefetch_thread = None
        self._prefetched_phrases = {}
        self._build()
        self._load_words()

    def _build(self):
        root = QVBoxLayout(self)
        root.setSpacing(10); root.setContentsMargins(20, 14, 20, 14)

        # ── Top bar ──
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
        self.btn_quit.clicked.connect(self._end)
        top.addWidget(self.btn_quit)

        self.progress = QProgressBar(); self.progress.setFixedHeight(18)
        top.addWidget(self.progress)

        self.score_lbl = QLabel("✓ 0  ✗ 0")
        self.score_lbl.setStyleSheet("font-size:15px; font-weight:bold;")
        self.score_lbl.setFixedWidth(130)
        self.score_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        top.addWidget(self.score_lbl)
        root.addLayout(top)

        mode_lbl = QLabel("📝  MODE PHRASE — Devinez le mot manquant")
        mode_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mode_lbl.setStyleSheet(f"font-size:12px; color:{ACCENT2}; font-weight:bold; letter-spacing:2px;")
        root.addWidget(mode_lbl)

        # ── Carte phrase ──
        self.card = card_frame()
        self.card.setMinimumHeight(240)
        self.card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        
        cl = QVBoxLayout(self.card)
        cl.setSpacing(12)
        cl.addStretch()

        self.famille_lbl = QLabel("")
        self.famille_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.famille_lbl.setStyleSheet(f"font-size:11px; color:{ACCENT}; font-weight:bold; letter-spacing:2px;")
        cl.addWidget(self.famille_lbl)

        # Phrase
        self.phrase_lbl = QLabel("")
        self.phrase_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.phrase_lbl.setWordWrap(True)
        self.phrase_lbl.setStyleSheet("font-size:32px; font-weight:bold; color:#fff;")
        cl.addWidget(self.phrase_lbl)

        # Indice (Spoiler)
        self.hint_lbl = QLabel("")
        self.hint_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hint_lbl.setWordWrap(True)
        self.hint_lbl.setStyleSheet(f"font-size:16px; color:{TEXT_DIM}; font-style:italic;")
        self.hint_lbl.setCursor(Qt.CursorShape.PointingHandCursor)
        self.hint_lbl.mousePressEvent = self._reveal_hint
        cl.addWidget(self.hint_lbl)

        self.loading_lbl = QLabel("⏳ Génération de la phrase…")
        self.loading_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.loading_lbl.setStyleSheet(f"font-size:14px; color:{ACCENT2};")
        self.loading_lbl.setVisible(False)
        cl.addWidget(self.loading_lbl)

        # TTS
        tts_row = QHBoxLayout()
        self.btn_tts = QPushButton("🔊")
        self.btn_tts.setFixedSize(54, 54)
        self.btn_tts.setStyleSheet(f"font-size:28px; background:{BG3}; border:1px solid #2a2a4a; border-radius:12px;")
        self.btn_tts.clicked.connect(self._play_tts)
        tts_row.addWidget(self.btn_tts, alignment=Qt.AlignmentFlag.AlignCenter)
        cl.addLayout(tts_row)

        cl.addStretch()
        root.addWidget(self.card)

        # ── QCM / Write (Idem) ──
        self.ans_widget = QWidget()
        ans_grid = QGridLayout(self.ans_widget); ans_grid.setSpacing(10)
        self.ans_btns = []
        self.correct_idx = -1
        for i in range(4):
            b = QPushButton(); b.setMinimumHeight(64); b.setStyleSheet(BTN_ANS)
            b.clicked.connect(lambda _, idx=i: self._answer(idx))
            ans_grid.addWidget(b, i // 2, i % 2)
            self.ans_btns.append(b)
        root.addWidget(self.ans_widget)

        self.write_widget = QWidget()
        wl = QVBoxLayout(self.write_widget); wl.setSpacing(8)
        self.write_input = QLineEdit()
        self.write_input.setPlaceholderText("Tapez le mot manquant en kana…")
        self.write_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.write_input.setStyleSheet("font-size:22px; padding:14px; border:2px solid #2a2a4a; border-radius:10px;")
        self.write_input.returnPressed.connect(self._submit_write)
        wl.addWidget(self.write_input)
        self.btn_submit = accent_btn("✓  Valider", ACCENT2)
        self.btn_submit.clicked.connect(self._submit_write)
        wl.addWidget(self.btn_submit, alignment=Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.write_widget)

        self.feedback = QLabel("")
        self.feedback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.feedback.setStyleSheet("font-size:14px;")
        self.feedback.setFixedHeight(36)
        root.addWidget(self.feedback)

        self.btn_next = QPushButton("Suivant  →")
        self.btn_next.setStyleSheet(f"background:{BG4}; font-size:15px; font-weight:bold; padding:10px 40px; border-radius:9px;")
        sp = self.btn_next.sizePolicy(); sp.setRetainSizeWhenHidden(True)
        self.btn_next.setSizePolicy(sp); self.btn_next.setVisible(False)
        self.btn_next.clicked.connect(self._next)
        root.addWidget(self.btn_next, alignment=Qt.AlignmentFlag.AlignCenter)

    def _load_words(self):
        cfg = self.config
        self.words = list(db.get_words_for_session(
            cfg.get("famille"), cfg["size"], "random",
            cfg.get("focus_only", False), cfg.get("deck_id")
        ))
        random.shuffle(self.words)
        if not self.words:
            GakuDialog.warn(self, "Aucun mot", "Aucun mot disponible pour ces paramètres.")
            self.session_ended.emit({"total": 0, "correct": 0, "pct": 0, "paused": False})
            return
        self.session_id = db.create_session("phrase", cfg.get("famille") or "all", cfg)
        self._update_progress()
        self._generate_and_show()

    def _generate_and_show(self):
        if self.cur >= len(self.words):
            self._end(); return

        self.answered = False
        word = self.words[self.cur]

        self.phrase_lbl.setText("")
        self.hint_lbl.setText("")
        self.ans_widget.setVisible(False)
        self.write_widget.setVisible(False)
        self.feedback.setText("")
        self.btn_next.setVisible(False)
        self.famille_lbl.setText((word.get("famille", "") or "").upper())

        if self.cur in self._prefetched_phrases:
            self._on_phrase_ready(self._prefetched_phrases[self.cur])
        else:
            self.loading_lbl.setVisible(True)
            self._gen_thread = pg.PhraseGeneratorThread(word)
            self._gen_thread.result_ready.connect(self._on_phrase_ready)
            self._gen_thread.error.connect(self._on_phrase_error)
            self._gen_thread.start()

    def _on_phrase_ready(self, phrase_data: dict):
        self._current_phrase = phrase_data
        self.loading_lbl.setVisible(False)

        self.use_kana_only = _get_settings().value("phrase_kana_only", False, type=bool)
        
        # On lit directement les bonnes clés
        display = phrase_data["phrase_trou_kana"] if self.use_kana_only else phrase_data["phrase_trou_kanji"]
        hint_text = phrase_data.get("traduction", "")

        display_html = display.replace("＿＿＿＿", f'<span style="color:{ACCENT}; font-weight:bold; font-size:38px;">＿＿＿＿</span>')
        self.phrase_lbl.setText(display_html)
        self.phrase_lbl.setTextFormat(Qt.TextFormat.RichText)

        # Le Spoiler avec le mot "Indice :"
        self._current_hint_text = hint_text
        self._hint_revealed = False
        spoiler_style = "background-color:#3a3a5a; color:#3a3a5a; border-radius:6px; padding: 2px 10px;"
        self.hint_lbl.setText(f"<span style='color:#6c6c8a; font-weight:bold;'>Indice : </span><span style='{spoiler_style}'>[Traduction masquée - Cliquez pour révéler]</span>")

        word = self.words[self.cur]
        write_mode = self.config.get("write_mode", False)
        self.ans_widget.setVisible(not write_mode)
        self.write_widget.setVisible(write_mode)

        if not write_mode:
            correct_txt = word["kana"]
            dist = db.get_distractors(word, 3, self.config.get("deck_id"))
            choices = [correct_txt] + [d["kana"] for d in dist][:3]
            while len(choices) < 4: choices.append("—")
            random.shuffle(choices)
            self.correct_idx = choices.index(correct_txt)
            for btn, ans in zip(self.ans_btns, choices):
                btn.setText(ans); btn.setEnabled(True); btn.setStyleSheet(BTN_ANS)
        else:
            self.write_input.clear(); self.write_input.setEnabled(True)
            self.write_input.setStyleSheet("font-size:22px; padding:14px; border:2px solid #2a2a4a; border-radius:10px;")
            self.btn_submit.setEnabled(True)
            QTimer.singleShot(100, self.write_input.setFocus)

        self._fade = FadeAnim(self.card, 400, 0.0, 1.0)
        self._prefetch_next()

    def _reveal_hint(self, event=None):
        if hasattr(self, '_hint_revealed') and not self._hint_revealed:
            self._hint_revealed = True
            self.hint_lbl.setText(f"<span style='color:#6c6c8a; font-weight:bold;'>Indice : </span>💡 {self._current_hint_text}")

    def _prefetch_next(self):
        next_idx = self.cur + 1
        if next_idx < len(self.words) and next_idx not in self._prefetched_phrases:
            self._prefetch_thread = pg.PhraseGeneratorThread(self.words[next_idx])
            self._prefetch_thread.result_ready.connect(lambda data, idx=next_idx: self._on_prefetch_ready(data, idx))
            self._prefetch_thread.start()

    def _on_prefetch_ready(self, data: dict, idx: int):
        self._prefetched_phrases[idx] = data

    def _on_phrase_error(self, err_msg: str):
        if hasattr(self, 'loading_lbl'): self.loading_lbl.setVisible(False)
        self.use_kana_only = _get_settings().value("phrase_kana_only", True, type=bool)
        self.phrase_lbl.setText("⚠️ Erreur avec l'IA")
        self.phrase_lbl.setStyleSheet(f"font-size:28px; font-weight:bold; color:{RED};")
        self.hint_lbl.setText("Vérifiez votre connexion internet ou votre clé API Gemini.")
        self.btn_next.setVisible(True)
        self._prefetch_next()

    def _submit_write(self):
        if self.answered: return
        typed = self.write_input.text().strip()
        if not typed: return
        self.write_input.setEnabled(False); self.btn_submit.setEnabled(False)
        word = self.words[self.cur]
        ok = typed.lower() == word["kana"].lower() or kd.check_romaji(typed, word.get("romaji", ""))
        self._process_answer(ok, word)

    def _answer(self, idx: int):
        if self.answered: return
        word = self.words[self.cur]
        ok = (idx == self.correct_idx)
        for i, btn in enumerate(self.ans_btns):
            btn.setEnabled(False)
            if i == self.correct_idx: btn.setStyleSheet(BTN_ANS_OK)
            elif i == idx and not ok: btn.setStyleSheet(BTN_ANS_FAIL)
        self._process_answer(ok, word)

    def _process_answer(self, ok: bool, word):
        self.answered = True
        if ok: self.correct += 1

        if sfx_enabled(): play_sfx("correct" if ok else "wrong", sfx_vol())

        # Flash card
        color = GREEN if ok else RED
        bg = "#071f10" if ok else "#1f0707"
        style_on = f"QFrame#card {{ background:{bg}; border-radius:16px; border:2px solid {color}; }}"
        QTimer.singleShot(100, lambda: self.card.setStyleSheet(style_on))
        QTimer.singleShot(250, lambda: self.card.setStyleSheet(""))
        QTimer.singleShot(400, lambda: self.card.setStyleSheet(style_on))
        QTimer.singleShot(550, lambda: self.card.setStyleSheet(""))

        db.update_word_after_answer(word["id"], ok)
        if self.session_id: db.add_session_detail(self.session_id, word["id"], ok)

        old = word["niveau_maitrise"]; new = min(old + 1, 5) if ok else max(old - 1, 0)
        fb = "✅ Correct !" if ok else f"❌ Faux. Le mot était : {word['kana']}"
        self.feedback.setText(f"{fb}   {old} → {new}")
        self.feedback.setStyleSheet(f"font-size:13px; color:{GREEN if ok else RED};")

        # Mise à jour Phrase & Spoiler
        if self._current_phrase:
            display = self._current_phrase["phrase_trou_kana"] if getattr(self, 'use_kana_only', False) else self._current_phrase["phrase_trou_kanji"]
            
            word_color = GREEN if ok else RED
            updated_html = display.replace("＿＿＿＿", f'<span style="color:{word_color}; font-weight:bold; font-size:38px;">{word["kana"]}</span>')
            self.phrase_lbl.setText(updated_html)
            self._reveal_hint()

        if auto_tts():
            expected_cur = self.cur
            QTimer.singleShot(1200, lambda c=expected_cur: self._play_tts_safe(c))

        self._update_progress()
        self.btn_next.setVisible(True)

    def _next(self):
        self.cur += 1; self._update_progress(); self._generate_and_show()

    def _update_progress(self):
        total = len(self.words); done = self.cur; wrong = done - self.correct
        self.progress.setRange(0, total); self.progress.setValue(done)
        self.progress.setFormat(f"  {done} / {total}")
        self.score_lbl.setText(f"✓ {self.correct}   ✗ {wrong}")

    def _play_tts(self):
        if not self._current_phrase: return
        text = self._current_phrase["phrase_kana"] if getattr(self, 'use_kana_only', False) else self._current_phrase["phrase_kanji"]
            
        if not text or (self._tts_thread and self._tts_thread.isRunning()): return
        self._tts_thread = TTSThread(text, tts_vol())
        self._tts_thread.start()

    def _play_tts_safe(self, expected_index):
        if self.cur == expected_index: self._play_tts()

    def _end(self):
        total = self.cur; pct = round(self.correct / total * 100) if total else 0
        if self.session_id: db.finish_session(self.session_id, total, self.correct)
        self.session_ended.emit({"total": total, "correct": self.correct, "pct": pct, "paused": False})

# ══════════════════════════════════════════════════════════════════════════════
# QUIZ : SESSION (V2 intégral — avec TTS auto, timer, flash, pause/reprise)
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

    def _build(self):
        root = QVBoxLayout(self)
        root.setSpacing(10); root.setContentsMargins(20,14,20,14)

        # ── Top bar ──
        top = QHBoxLayout()
        self.btn_pause = QPushButton("⏸️ Pause")
        self.btn_pause.setFixedWidth(100)
        self.btn_pause.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pause.setStyleSheet(f"""
            QPushButton {{ background: transparent; color: {ORANGE}; border: 2px solid #332a0d; border-radius: 8px; font-weight: bold; }}
            QPushButton:hover {{ background: {ORANGE}; color: #fff; border: 2px solid {ORANGE}; }}
        """)
        self.btn_pause.clicked.connect(self._pause)
        top.addWidget(self.btn_pause)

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

        # ── Timer bar ──
        self.timer_bar = QProgressBar()
        self.timer_bar.setFixedHeight(8)
        self.timer_bar.setTextVisible(False)
        self.timer_bar.setStyleSheet(
            f"QProgressBar::chunk {{ background:{ORANGE}; border-radius:4px; }}"
        )
        self.timer_bar.setVisible(False)
        root.addWidget(self.timer_bar)

        # ── Carte ──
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

        # ── QCM ──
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

        # ── Écriture ──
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

        # ── Feedback ──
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

    # ── Logique ──

    def _load_words(self):
        if self.resume_state:
            self.words = self.resume_state["words"]
            self.cur = self.resume_state["cur"]
            self.correct = self.resume_state["correct"]
            self.session_id = self.resume_state["session_id"]
            if timer_enabled():
                self._timer_val = self.resume_state.get("timer_val", timer_secs() * 10)
                self._resumed_timer = True
            self._update_progress()
            self._show_q()
        else:
            cfg   = self.config
            limit = 500 if self.is_infini else cfg["size"]
            self.words = list(db.get_words_for_session(
                cfg["famille"], limit, cfg["mode"],
                cfg.get("focus_only", False), cfg.get("deck_id")
            ))
            random.shuffle(self.words)
            if not self.words:
                GakuDialog.warn(self, "Aucun mot", "Aucun mot disponible pour ces paramètres.")
                self.session_ended.emit({"total":0,"correct":0,"pct":0, "paused": False})
                return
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
        if dir_mode == 2:
            self.current_rev = random.choice([True, False])
        else:
            self.current_rev = (dir_mode == 1)

        rev = self.current_rev
        self.famille_lbl.setText((word.get("famille","") or "").upper())

        if not rev:
            self.main_lbl.setStyleSheet("font-size:62px; font-weight:bold; color:#fff;")
            self.main_lbl.setText(word["kana"] or "")
            self.second_lbl.setText(word.get("kanji","") or "")
            self.third_lbl.setText(word.get("romaji","") or "")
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
                elif dm == 1: return w.get("romaji","")
                return f"{w['kana']} ({w.get('romaji','')})"
            correct_txt = fmt(word)

        self.ans_widget.setVisible(not self.write_mode)
        self.write_widget.setVisible(self.write_mode)

        if not self.write_mode:
            dist = db.get_distractors(word, 3, self.config.get("deck_id"))
            if not rev:
                wrongs = [d["traduction"] for d in dist]
            else:
                s  = _get_settings(); dm = s.value("reverse_display", 0, type=int)
                def fmt2(w):
                    if dm==0: return w["kana"]
                    elif dm==1: return w.get("romaji","")
                    return f"{w['kana']} ({w.get('romaji','')})"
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
        self._waiting_next = False
        self.write_input.setReadOnly(False)

        # Timer
        use_timer = timer_enabled()
        self.timer_bar.setVisible(use_timer)
        if use_timer:
            if not hasattr(self, '_resumed_timer') or not self._resumed_timer:
                self._timer_val = timer_secs() * 10
            else:
                self._resumed_timer = False
            self.timer_bar.setRange(0, timer_secs() * 10)
            self.timer_bar.setValue(self._timer_val)
            self._timer.start(100)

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

        if sfx_enabled():
            play_sfx("correct" if ok else "wrong", sfx_vol())
        self._flash_card(ok)

        db.update_word_after_answer(word["id"], ok)
        if self.session_id:
            db.add_session_detail(self.session_id, word["id"], ok)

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

        # Auto-TTS après réponse
        if auto_tts():
            expected_cur = self.cur
            delay = 1000 if ok else 1150
            QTimer.singleShot(delay, lambda c=expected_cur: self._play_tts_safe(c))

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
        text = self.words[self.cur]["kana"] or self.words[self.cur].get("kanji","") or ""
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
        GakuDialog.info(self, "Quiz en pause",
            "La session a été mise en pause.\nVous la retrouverez dans l'onglet Statistiques (Historique).")
        self.session_ended.emit({"total": 0, "correct": 0, "pct": 0, "paused": True})

    def _end(self):
        self._timer.stop()
        total = self.cur; pct = round(self.correct/total*100) if total else 0
        if self.session_id:
            db.finish_session(self.session_id, total, self.correct)
        self.session_ended.emit({"total":total,"correct":self.correct,"pct":pct, "paused": False})

    # ── Animations ──

    def _animate_card_in(self):
        self._fade_anim = FadeAnim(self.card, duration=500, start=0.0, end=1.0)

    def _flash_card(self, ok: bool):
        color  = GREEN if ok else RED
        bg     = "#071f10" if ok else "#1f0707"
        style_on = f"QFrame#card {{ background:{bg}; border-radius:16px; border:2px solid {color}; }}"
        style_off = ""
        delay = 500
        QTimer.singleShot(delay,       lambda: self.card.setStyleSheet(style_on))
        QTimer.singleShot(delay + 150, lambda: self.card.setStyleSheet(style_off))
        QTimer.singleShot(delay + 300, lambda: self.card.setStyleSheet(style_on))
        QTimer.singleShot(delay + 450, self._reset_card_style)

    def _reset_card_style(self):
        self.card.setStyleSheet("")


# ══════════════════════════════════════════════════════════════════════════════
# QUIZ WIDGET (orchestrateur — V2 + mode Anki V3)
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

        # Vérification préalable : au moins un mot disponible
        if not resume_state:
            preview = db.get_words_for_session(
                cfg.get("famille"), cfg["size"], "random",
                cfg.get("focus_only", False), cfg.get("deck_id")
            )
            if not preview:
                GakuDialog.warn(self, "Aucun mot disponible",
                    "Aucune carte ne correspond à ces paramètres.\n"
                    "Vérifiez le deck, la famille ou les filtres sélectionnés.")
                return  # ← on ne lance rien

        if self.session:
            self.stack.removeWidget(self.session); self.session.deleteLater()
        if cfg.get("mode") == "anki":
            self.session = AnkiSessionWidget(cfg)
        elif cfg.get("mode") == "phrase":
            self.session = PhraseSessionWidget(cfg)
        else:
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
        if total > 0 and not res.get("paused"):
            emoji = "🏆" if pct >= 80 else "📚" if pct >= 60 else "💪"
            GakuDialog.info(self, "Session terminée",
                f"{emoji}  Score : {correct}/{total}  ({pct}%)\n\n"
                + ("Excellent !" if pct>=80 else "Continue ainsi !" if pct>=60 else "Reviens demain !"))
        self.config_w.refresh_familles()
        self.stack.setCurrentWidget(self.config_w)

    def refresh(self):
        self.config_w.refresh_familles()


# ══════════════════════════════════════════════════════════════════════════════
# KANA QUIZ (V2 intégral — sélection + 4 phases + TTS safe)
# ══════════════════════════════════════════════════════════════════════════════

class KanaGroupSelector(QWidget):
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
            grid = QGridLayout()
            grid.setSpacing(12)
            row = 0; col = 0
            for g in groups:
                if g not in data: continue
                pairs = data[g]
                k_str = " · ".join(p[0] for p in pairs)
                r_str = " · ".join(p[1] for p in pairs)
                chk = QCheckBox(f"  {k_str}   ({r_str})")
                chk.setCursor(Qt.CursorShape.PointingHandCursor)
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
                if col > 1: col = 0; row += 1
            lay.addLayout(grid)
        lay.addStretch()
        scroll.setWidget(container)
        root.addWidget(scroll)

    def _toggle(self, group, checked):
        if checked: self.selected.add(group)
        else: self.selected.discard(group)
        self.selection_changed.emit()

    def _select_all(self):
        for g, chk in self._checkboxes.items():
            chk.blockSignals(True); chk.setChecked(True); chk.blockSignals(False)
            self.selected.add(g)
        self.selection_changed.emit()

    def _select_none(self):
        for g, chk in self._checkboxes.items():
            chk.blockSignals(True); chk.setChecked(False); chk.blockSignals(False)
            self.selected.discard(g)
        self.selection_changed.emit()

    def get_selected_kana(self):
        return kd.get_kana_for_groups(list(self.selected), self.script)


class KanaQuizSession(QWidget):
    session_done = pyqtSignal()
    PHASES = [
        ("Lvl 1", "QCM Kana → Romaji"),
        ("Lvl 2", "QCM Romaji → Kana"),
        ("Lvl 3", "Écriture Kana → Romaji"),
        ("Lvl 4", "Mot composé → Romaji"),
    ]

    def __init__(self, kana_list, phases, parent=None):
        super().__init__(parent)
        self.kana_list  = kana_list
        self.phases     = phases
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
            QPushButton {{ background: transparent; color: {ACCENT};
                border: 2px solid #3a0d0d; border-radius: 8px; font-weight: bold; }}
            QPushButton:hover {{ background: {ACCENT}; color: #fff; border: 2px solid {ACCENT}; }}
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

        self.feedback = QLabel("")
        self.feedback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.feedback.setStyleSheet("font-size:14px; font-weight:bold;")
        self.feedback.setFixedHeight(30)
        root.addWidget(self.feedback)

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
        cl.addWidget(self.btn_tts, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.q_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.q_label.setWordWrap(True)
        self.q_label.setStyleSheet("font-size:72px; font-weight:bold; color:#fff;")
        cl.addWidget(self.q_label)
        root.addWidget(self.card)

        self.qcm_widget = QWidget()
        qg = QGridLayout(self.qcm_widget); qg.setSpacing(10)
        self.ans_btns = []
        for i in range(4):
            b = QPushButton(); b.setMinimumHeight(62); b.setStyleSheet(BTN_ANS)
            b.clicked.connect(lambda _, idx=i: self._answer_qcm(idx))
            qg.addWidget(b, i//2, i%2); self.ans_btns.append(b)
        root.addWidget(self.qcm_widget)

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

        self.btn_next = QPushButton("Suivant  →")
        self.btn_next.setStyleSheet(f"background:{BG4}; font-size:15px; font-weight:bold; padding:10px 40px; border-radius:9px;")
        sp = self.btn_next.sizePolicy()
        sp.setRetainSizeWhenHidden(True)
        self.btn_next.setSizePolicy(sp)
        self.btn_next.setVisible(False)
        self.btn_next.clicked.connect(self._next)
        root.addWidget(self.btn_next, alignment=Qt.AlignmentFlag.AlignCenter)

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
            pct = round(self.ph_correct / len(self.queue) * 100) if self.queue else 0
            GakuDialog.info(self, f"Phase {self.phases[self.phase_idx]+1} terminée",
                f"Score : {self.ph_correct}/{len(self.queue)} ({pct}%)\n\n"
                + ("Parfait ! Passons à la phase suivante." if pct >= 80 else "Continue, la prochaine phase t'attend !"))
            self.phase_idx += 1; self._start_phase(); return

        ph = self.phases[self.phase_idx]
        kana, rom = self.queue[self.q_idx]
        is_write = ph in (2, 3)
        is_word  = ph == 3

        self.qcm_widget.setVisible(not is_write)
        self.write_widget.setVisible(is_write)
        self.feedback.setText(""); self.btn_next.setVisible(False)
        self.btn_tts.setVisible(False)
        self.progress.setValue(self.q_idx)

        if is_word:
            if len(self.kana_list) >= 2:
                k2, r2 = random.choice([k for k in self.kana_list if k[0] != kana])
                self.current_kana = kana + k2; self.current_romaji = rom + r2
            else:
                self.current_kana = kana; self.current_romaji = rom
            self.q_label.setText(self.current_kana)
            self.q_label.setStyleSheet("font-size:72px; font-weight:bold; color:#fff;")
            self.write_input.clear(); self.write_input.setEnabled(True)
            self.btn_validate.setEnabled(True)
            QTimer.singleShot(100, self.write_input.setFocus)
        elif is_write:
            self.current_kana = kana; self.current_romaji = rom
            self.q_label.setText(kana)
            self.q_label.setStyleSheet("font-size:72px; font-weight:bold; color:#fff;")
            self.write_input.clear(); self.write_input.setEnabled(True)
            self.btn_validate.setEnabled(True)
            QTimer.singleShot(100, self.write_input.setFocus)
        elif ph == 0:
            self.current_kana = kana; self.current_romaji = rom
            self.q_label.setText(kana)
            self.q_label.setStyleSheet("font-size:72px; font-weight:bold; color:#fff;")
            pool = [p for p in self.kana_list if p[0] != kana]
            wrongs = random.sample(pool, min(3, len(pool)))
            choices = [rom] + [w[1] for w in wrongs]
            while len(choices) < 4: choices.append("?")
            random.shuffle(choices)
            self.correct_idx = choices.index(rom)
            for btn, c in zip(self.ans_btns, choices):
                btn.setText(c); btn.setEnabled(True)
                btn.setStyleSheet(BTN_ANS + "QPushButton { font-size:32px; }")
        else:
            self.current_kana = kana; self.current_romaji = rom
            self.q_label.setText(rom)
            self.q_label.setStyleSheet("font-size:72px; font-weight:bold; color:#fff;")
            pool = [p for p in self.kana_list if p[0] != kana]
            wrongs = random.sample(pool, min(3, len(pool)))
            choices = [kana] + [w[0] for w in wrongs]
            while len(choices) < 4: choices.append("?")
            random.shuffle(choices)
            self.correct_idx = choices.index(kana)
            for btn, c in zip(self.ans_btns, choices):
                btn.setText(c); btn.setEnabled(True)
                btn.setStyleSheet(BTN_ANS + "QPushButton { font-size:30px; }")

    def _answer_qcm(self, idx):
        ok = (idx == self.correct_idx)
        ph = self.phases[self.phase_idx]
        is_kana_choice = (ph == 1)  # Lv2 : romaji → kana (gros texte)
        font_extra = "QPushButton { font-size:30px; }" if ph == 1 else \
                     "QPushButton { font-size:32px; }" if ph == 0 else ""
        for i, btn in enumerate(self.ans_btns):
            btn.setEnabled(False)
            if i == self.correct_idx:       btn.setStyleSheet(BTN_ANS_OK + font_extra)
            elif i == idx and not ok:       btn.setStyleSheet(BTN_ANS_FAIL + font_extra)
            else:                           btn.setStyleSheet(BTN_ANS + font_extra)
        self._process(ok)

    def _answer_write(self):
        if getattr(self, '_waiting_next', False):
            self._next()
            return
        typed = self.write_input.text().strip()
        if not typed: return
        self.write_input.setEnabled(False); self.btn_validate.setEnabled(False)
        ok = kd.check_romaji(typed, self.current_romaji)
        col = GREEN if ok else RED
        self.write_input.setStyleSheet(f"font-size:24px; padding:14px; border:2px solid {col}; border-radius:10px;")
        self._process(ok)

    def _process(self, ok):
        self.total += 1
        ph = self.phases[self.phase_idx]
        is_write = ph in (2, 3)

        if ok:
            self.correct += 1; self.ph_correct += 1
            if sfx_enabled(): play_sfx("correct", sfx_vol())
            self.feedback.setText(f"✅  {self.current_kana} = {self.current_romaji}")
            self.feedback.setStyleSheet(f"font-size:13px; color:{GREEN}; font-weight:bold;")
        else:
            if sfx_enabled(): play_sfx("wrong", sfx_vol())
            self.feedback.setText(f"❌  Réponse : {self.current_romaji}")
            self.feedback.setStyleSheet(f"font-size:13px; color:{RED}; font-weight:bold;")

        # Flash carte
        color = GREEN if ok else RED
        bg    = "#071f10" if ok else "#1f0707"
        style_on  = f"QFrame#card {{ background:{bg}; border-radius:16px; border:2px solid {color}; }}"
        style_off = ""
        delay = 500
        QTimer.singleShot(delay,       lambda: self.card.setStyleSheet(style_on))
        QTimer.singleShot(delay + 150, lambda: self.card.setStyleSheet(style_off))
        QTimer.singleShot(delay + 300, lambda: self.card.setStyleSheet(style_on))
        QTimer.singleShot(delay + 450, lambda: self.card.setStyleSheet(style_off))

        self.score_lbl.setText(f"✓ {self.correct}  ✗ {self.total-self.correct}")

        if is_write:
            # Auto-avance : Entrée ou délai automatique
            self._waiting_next = True
            delay_ms = 700 if ok else 1400
            self._auto_timer = QTimer(self)
            self._auto_timer.setSingleShot(True)
            self._auto_timer.timeout.connect(self._auto_next)
            self._auto_timer.start(delay_ms)
            # Remettre le focus sur l'input pour que Entrée fonctionne
            self.write_input.setEnabled(True)
            self.write_input.setReadOnly(True)
            QTimer.singleShot(50, self.write_input.setFocus)
            self.btn_next.setVisible(False)
        else:
            self.btn_next.setVisible(False)
            delay_ms = 600 if ok else 1200
            self._auto_timer = QTimer(self)
            self._auto_timer.setSingleShot(True)
            self._auto_timer.timeout.connect(self._auto_next)
            self._auto_timer.start(delay_ms)

        if auto_tts():
            expected_idx = self.q_idx
            tts_delay = 800 if ok else 1200
            QTimer.singleShot(tts_delay, lambda c=expected_idx: self._play_tts_safe(c))

    def _auto_next(self):
        self._next()

    def _next(self):
        self._waiting_next = False
        if hasattr(self, '_auto_timer') and self._auto_timer.isActive():
            self._auto_timer.stop()
        self.q_idx += 1
        self.write_input.setStyleSheet("font-size:24px; padding:14px; border:2px solid #2a2a4a; border-radius:10px;")
        self.write_input.setReadOnly(False)
        self._show_q()

    

    def _show_results(self):
        pct = round(self.correct / self.total * 100) if self.total else 0
        GakuDialog.info(self, "🎌 Session Kana terminée",
            f"Score final : {self.correct}/{self.total} ({pct}%)\n\n"
            + ("Parfait ! Tu maîtrises ces kana ! 🏆" if pct>=90 else
               "Très bien ! Continue à pratiquer ! 📚" if pct>=70 else
               "Reviens demain pour consolider ! 💪"))
        self.session_done.emit()

    def _play_tts(self):
        if not hasattr(self, 'current_kana') or not self.current_kana: return
        if self._tts and self._tts.isRunning(): return
        self._tts = TTSThread(self.current_kana, tts_vol())
        self._tts.start()

    def _play_tts_safe(self, expected_index):
        if self.q_idx == expected_index:
            self._play_tts()


class KanaQuizWidget(QWidget):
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
        root  = QHBoxLayout(sel_w)
        root.setSpacing(0); root.setContentsMargins(0,0,0,0)

        # Panneau gauche
        left = QWidget()
        left.setFixedWidth(240)
        left.setStyleSheet(f"background:{BG2}; border-right:1px solid #1e1e38;")
        ll = QVBoxLayout(left); ll.setContentsMargins(20,20,20,20); ll.setSpacing(16)

        t = QLabel("🔤  Quiz Kana"); t.setObjectName("title"); ll.addWidget(t)
        ll.addWidget(h_sep())

        script_lbl = QLabel("Script")
        script_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; font-weight:bold; letter-spacing:1px;")
        ll.addWidget(script_lbl)

        script_row = QVBoxLayout(); script_row.setSpacing(8)
        self.btn_hira = QPushButton("ひ  Hiragana")
        self.btn_kata = QPushButton("カ  Katakana")
        for b in (self.btn_hira, self.btn_kata):
            b.setCheckable(True); b.setFixedHeight(40)
            b.setStyleSheet(f"""
                QPushButton {{ background:{BG3}; color:{TEXT_DIM}; border:1px solid #252540;
                    border-radius:8px; font-size:15px; font-weight:bold; }}
                QPushButton:checked {{ background:{ACCENT2}22; color:{ACCENT2}; border:1px solid {ACCENT2}; }}
                QPushButton:hover {{ background:#1e2a40; color:{TEXT}; }}
            """)
        self.btn_hira.setChecked(True)
        self.btn_hira.clicked.connect(lambda: self._switch_script("hiragana"))
        self.btn_kata.clicked.connect(lambda: self._switch_script("katakana"))
        script_row.addWidget(self.btn_hira); script_row.addWidget(self.btn_kata)
        ll.addLayout(script_row)

        phase_lbl = QLabel("Phases d'entraînement")
        phase_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; font-weight:bold;")
        ll.addWidget(phase_lbl)

        self.phase_checks = []
        for i, (ph, desc) in enumerate([
            ("Lvl 1","QCM : Kana → Romaji"), ("Lvl 2","QCM : Romaji → Kana"),
            ("Lvl 3","Écriture : Kana → Romaji"), ("Lvl 4","Mot composé → Romaji"),
        ]):
            chk = QCheckBox(f"{ph}  –  {desc}")
            chk.setChecked(i < 2)
            chk.setStyleSheet("font-size:14px;")
            self.phase_checks.append(chk); ll.addWidget(chk)

        ll.addWidget(h_sep())

        sel_lbl = QLabel("Sélection rapide")
        sel_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; font-weight:bold;")
        ll.addWidget(sel_lbl)

        sel_row = QHBoxLayout(); sel_row.setSpacing(8)
        b_all  = QPushButton("☑ Tout"); b_none = QPushButton("☐ Rien")
        for b in (b_all, b_none):
            b.setFixedHeight(32)
            b.setStyleSheet(f"font-size:14px; padding:4px 12px; border-radius:7px;")
        b_all.clicked.connect(self._select_all)
        b_none.clicked.connect(self._select_none)
        sel_row.addWidget(b_all); sel_row.addWidget(b_none); sel_row.addStretch()
        ll.addLayout(sel_row)

        self.info_kana = QLabel("0 kana sélectionné(s)")
        self.info_kana.setStyleSheet(f"color:{TEXT_DIM}; font-size:14px;")
        ll.addWidget(self.info_kana)
        ll.addStretch()

        self.start_btn = accent_btn("▶  Démarrer")
        self.start_btn.setFixedHeight(44)
        self.start_btn.clicked.connect(self._start_session)
        ll.addWidget(self.start_btn)

        root.addWidget(left)

        # Panneau droit
        right = QWidget()
        right.setStyleSheet("background:transparent;")
        rl = QVBoxLayout(right); rl.setContentsMargins(16,16,16,16); rl.setSpacing(10)

        grid_title = QLabel("Groupes à réviser")
        grid_title.setStyleSheet(f"color:{TEXT_DIM}; font-size:11px; font-weight:bold; letter-spacing:1px;")
        rl.addWidget(grid_title)

        self.grid_widget = QWidget()
        rl.addWidget(self.grid_widget)

        self._current_script = "hiragana"
        self.sel_h = KanaGroupSelector("hiragana")
        self.sel_k = KanaGroupSelector("katakana")
        self.sel_h.selection_changed.connect(self._update_kana_count)
        self.sel_k.selection_changed.connect(self._update_kana_count)
        self._active_selector = self.sel_h

        self._grid_stack = QStackedWidget(self.grid_widget)
        self._grid_stack.addWidget(self.sel_h)
        self._grid_stack.addWidget(self.sel_k)
        grid_lay = QVBoxLayout(self.grid_widget)
        grid_lay.setContentsMargins(0,0,0,0); grid_lay.setSpacing(0)
        grid_lay.addWidget(self._grid_stack)

        root.addWidget(right)
        self.stack.addWidget(sel_w)

    def _switch_script(self, script):
        self._current_script = script
        self._active_selector = self.sel_h if script == "hiragana" else self.sel_k
        self.btn_hira.setChecked(script == "hiragana")
        self.btn_kata.setChecked(script == "katakana")
        self._grid_stack.setCurrentIndex(0 if script == "hiragana" else 1)
        self._update_kana_count()

    def _select_all(self):  self._active_selector._select_all()
    def _select_none(self): self._active_selector._select_none()

    def _update_kana_count(self):
        total = len(self.sel_h.get_selected_kana()) + len(self.sel_k.get_selected_kana())
        self.info_kana.setText(f"{total} kana sélectionné(s)")

    def _start_session(self):
        kana = self.sel_h.get_selected_kana() + self.sel_k.get_selected_kana()
        phases = [i for i, chk in enumerate(self.phase_checks) if chk.isChecked()]
        if not kana:
            GakuDialog.warn(self, "Aucun kana", "Sélectionnez au moins un groupe de kana."); return
        if not phases:
            GakuDialog.warn(self, "Aucune phase", "Cochez au moins une phase d'entraînement."); return
        if self.session:
            self.stack.removeWidget(self.session); self.session.deleteLater()
        self.session = KanaQuizSession(kana, phases)
        self.session.session_done.connect(lambda: self.stack.setCurrentIndex(0))
        self.stack.addWidget(self.session)
        self.stack.setCurrentWidget(self.session)


# ══════════════════════════════════════════════════════════════════════════════
# KANJI (V2 intégral — kanjiapi.dev)
# ══════════════════════════════════════════════════════════════════════════════

KANJI_LISTS = {
    "JLPT N5 (Débutant)": "jlpt-5", "JLPT N4 (Basique)": "jlpt-4",
    "JLPT N3 (Intermédiaire)": "jlpt-3", "JLPT N2 (Avancé)": "jlpt-2",
    "JLPT N1 (Courant)": "jlpt-1", "Tous les Joyo (2136 kanji)": "joyo",
}

class KanjiApiThread(QThread):
    result_ready = pyqtSignal(dict)
    error        = pyqtSignal(str)
    
    def __init__(self, url, parent=None):
        super().__init__(parent)
        self.url = url
        
    def run(self):
        try:
            req = urllib_request.Request(self.url, headers={"User-Agent":"Gaku/3.0"})
            with urllib_request.urlopen(req, timeout=6) as resp:
                data = json.loads(resp.read().decode())
                
            # --- NOUVEAU : Traduction automatique de l'Anglais vers le Français ---
            if isinstance(data, dict) and "meanings" in data and data["meanings"]:
                # On regroupe les sens anglais (ex: "before / in front")
                meanings_en = " / ".join(data["meanings"][:4])
                from urllib.parse import quote
                
                # API publique et gratuite de Google Translate
                gt_url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=fr&dt=t&q={quote(meanings_en)}"
                try:
                    req_t = urllib_request.Request(gt_url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib_request.urlopen(req_t, timeout=3) as resp_t:
                        t_data = json.loads(resp_t.read().decode())
                        # Reconstitution de la phrase traduite
                        fr_meaning = "".join([sentence[0] for sentence in t_data[0]])
                        data["meanings_fr"] = fr_meaning.lower()
                except Exception as e:
                    print(f"Erreur de traduction : {e}")
                    data["meanings_fr"] = meanings_en # Fallback en anglais si pas d'internet
                    
            self.result_ready.emit({"list": data} if isinstance(data, list) else data)
        except Exception as e:
            self.error.emit(str(e))

class KanjiWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.kanji_list = []; self.cur_idx = 0
        self._api_thread = None; self._tts = None
        self._build()
        QTimer.singleShot(100, self._load_level)

    def _build(self):
        root = QVBoxLayout(self)
        root.setSpacing(14); root.setContentsMargins(20,16,20,16)

        t = QLabel("🈯  Kanji (kanjiapi.dev)"); t.setObjectName("title")
        root.addWidget(t); root.addWidget(h_sep())

        cfg_row = QHBoxLayout()
        self.level_cb = QComboBox()
        self.level_cb.addItems(list(KANJI_LISTS.keys()))
        self.level_cb.setMinimumWidth(180)
        cfg_row.addWidget(QLabel("Sélection :"))
        cfg_row.addWidget(self.level_cb)
        btn_load = accent_btn("📥 Charger", ACCENT2)
        btn_load.clicked.connect(self._load_level)
        cfg_row.addWidget(btn_load); cfg_row.addStretch()
        root.addLayout(cfg_row)

        self.status_lbl = QLabel("Sélectionnez un niveau et cliquez sur Charger.")
        self.status_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;")
        root.addWidget(self.status_lbl)

        nav = QHBoxLayout()
        nav_style = f"""
            QPushButton {{ background: transparent; color: {TEXT};
                border: 2px solid {BG4}; border-radius: 8px; font-weight: bold; }}
            QPushButton:hover {{ background: {BG4}; border: 2px solid {ACCENT2}; }}
            QPushButton:disabled {{ border: 2px solid #1a1a38; color: {TEXT_DIM}; }}
        """
        self.btn_prev = QPushButton("← Précédent"); self.btn_prev.setEnabled(False)
        self.btn_prev.setStyleSheet(nav_style); self.btn_prev.clicked.connect(self._prev)
        self.idx_lbl = QLabel("—"); self.idx_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.idx_lbl.setStyleSheet(f"color:{TEXT_DIM};")
        self.btn_next = QPushButton("Suivant →"); self.btn_next.setEnabled(False)
        self.btn_next.setStyleSheet(nav_style); self.btn_next.clicked.connect(self._next_k)
        nav.addWidget(self.btn_prev); nav.addStretch()
        nav.addWidget(self.idx_lbl); nav.addStretch()
        nav.addWidget(self.btn_next)
        root.addLayout(nav)

        self.kanji_card = card_frame(glow=True)
        self.kanji_card.setMinimumHeight(400)
        kl = QVBoxLayout(self.kanji_card); kl.setAlignment(Qt.AlignmentFlag.AlignCenter); kl.setSpacing(12)

        self.kanji_char = QLabel("—")
        self.kanji_char.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.kanji_char.setStyleSheet("font-size:110px; font-weight:bold; color:#fff;")
        kl.addWidget(self.kanji_char)

        # --- NOUVEAU : LA TRADUCTION MISE EN AVANT ---
        self.meanings_lbl = QLabel("—")
        self.meanings_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.meanings_lbl.setStyleSheet(f"font-size:26px; font-weight:bold; color:{ACCENT2};")
        self.meanings_lbl.setWordWrap(True)
        kl.addWidget(self.meanings_lbl)

        self.stroke_lbl = QLabel("")
        self.stroke_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.stroke_lbl.setStyleSheet(f"font-size:13px; color:{TEXT_DIM}; margin-bottom: 10px;")
        kl.addWidget(self.stroke_lbl)
        
        kl.addWidget(h_sep())

        # --- CORRECTION DES BLOCS DE LECTURE (Fini les mots coupés + Romaji) ---
        readings_row = QHBoxLayout()
        readings_row.setSpacing(16)
        for attr_kana, attr_romaji, title, color in [
            ("onyomi_lbl", "onyomi_romaji_lbl", "音読み (Onyomi)", ACCENT2), 
            ("kunyomi_lbl", "kunyomi_romaji_lbl", "訓読み (Kunyomi)", ACCENT),
        ]:
            box = QWidget()
            box.setStyleSheet(f"background:{BG3}; border-radius:10px;")
            bl = QVBoxLayout(box)
            bl.setContentsMargins(12, 12, 12, 12)
            
            tl = QLabel(title)
            tl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            tl.setStyleSheet(f"color:{color}; font-size:13px; font-weight:bold;")
            bl.addWidget(tl)
            
            lbl_w = QLabel("—")
            lbl_w.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_w.setStyleSheet("font-size:18px; font-weight:bold; color:#fff;")
            lbl_w.setWordWrap(True)
            bl.addWidget(lbl_w)
            
            # --- NOUVEAU : Label pour le Romaji ---
            lbl_r = QLabel("—")
            lbl_r.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_r.setStyleSheet(f"font-size:14px; color:{TEXT_DIM};")
            lbl_r.setWordWrap(True)
            bl.addWidget(lbl_r)
            
            setattr(self, attr_kana, lbl_w)
            setattr(self, attr_romaji, lbl_r) # On stocke la réf du romaji
            readings_row.addWidget(box)
            
        kl.addLayout(readings_row)

        btn_tts_k = QPushButton("🔊 Écouter"); btn_tts_k.setFixedWidth(130)
        btn_tts_k.setStyleSheet(f"background:{BG4}; border-radius:8px; padding: 8px; margin-top: 10px;")
        btn_tts_k.clicked.connect(self._play_tts)
        kl.addWidget(btn_tts_k, alignment=Qt.AlignmentFlag.AlignCenter)
        
        root.addWidget(self.kanji_card); root.addStretch()

    

    def _load_level(self):
        label = self.level_cb.currentText()
        endpoint = KANJI_LISTS[label]
        self.status_lbl.setText(f"Chargement de la liste ({label})…")
        t = KanjiApiThread(f"https://kanjiapi.dev/v1/kanji/{endpoint}")
        t.result_ready.connect(self._on_list)
        t.error.connect(lambda e: self.status_lbl.setText(f"Erreur réseau : {e}"))
        self._api_thread = t; t.start()

    def _on_list(self, data):
        self.kanji_list = data.get("list", [])
        random.shuffle(self.kanji_list); self.cur_idx = 0
        self.status_lbl.setText(f"{len(self.kanji_list)} kanji chargés avec succès !")
        self.btn_prev.setEnabled(True); self.btn_next.setEnabled(True)
        self._show_kanji()

    def _show_kanji(self):
        if not self.kanji_list: return
        kanji = self.kanji_list[self.cur_idx]
        self.idx_lbl.setText(f"{self.cur_idx+1} / {len(self.kanji_list)}")
        self.kanji_char.setText("⏳")
        self.onyomi_lbl.setText("…"); self.kunyomi_lbl.setText("…")
        self.meanings_lbl.setText("Traduction en cours…"); self.stroke_lbl.setText("")
        from urllib.parse import quote
        t = KanjiApiThread(f"https://kanjiapi.dev/v1/kanji/{quote(kanji)}")
        t.result_ready.connect(self._on_kanji)
        t.error.connect(lambda e: self.kanji_char.setText("❌"))
        self._api_thread = t; t.start()

    def _on_kanji(self, d):
        self.kanji_char.setText(d.get("kanji","?"))
        on_kana = "、".join(d.get("on_readings",[])) or "—"
        kun_kana = "、".join(d.get("kun_readings",[])) or "—"
        self.onyomi_lbl.setText(on_kana)
        self.kunyomi_lbl.setText(kun_kana)
        self.onyomi_romaji_lbl.setText(simple_kana_to_romaji(on_kana))
        self.kunyomi_romaji_lbl.setText(simple_kana_to_romaji(kun_kana))
        fr_text = d.get("meanings_fr", "—")
        self.meanings_lbl.setText(fr_text.capitalize())
        sc = d.get("stroke_count"); jlpt = d.get("jlpt")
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
        self._tts = TTSThread(kanji, tts_vol()); self._tts.start()


# ══════════════════════════════════════════════════════════════════════════════
# DECKS WIDGET (V3 — remplace "Mes Cartes" avec gestion multi-deck)
# avec édition carte, tri, sélection multiple, transfert, export
# ══════════════════════════════════════════════════════════════════════════════

class EditWordDialog(QDialog):
    """Dialogue d'ajout / modification d'une carte (identique V2)."""
    def __init__(self, word=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Modifier la carte" if word else "Ajouter une carte")
        self.setMinimumWidth(480); self.setModal(True)
        self.setStyleSheet(f"QDialog {{ background:{BG2}; }}")
        lay = QFormLayout(self); lay.setSpacing(12); lay.setContentsMargins(20,20,20,20)

        def inp(text=""):
            l = QLineEdit(text); l.setMinimumWidth(300); return l

        self.f_kana  = inp(word["kana"]           if word else "")
        self.f_kanji = inp(word.get("kanji","")   if word else "")
        self.f_romaji= inp(word.get("romaji","")  if word else "")
        self.f_trad  = inp(word["traduction"]     if word else "")
        self.f_fam   = inp(word.get("famille","") if word else "")
        self.f_sens  = inp(word.get("sens_exemple","") if word else "")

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
            GakuDialog.warn(self, "Champs requis", "Kana et Traduction sont obligatoires."); return
        self.accept()

    def values(self) -> dict:
        return {
            "kana": self.f_kana.text().strip(), "kanji": self.f_kanji.text().strip(),
            "romaji": self.f_romaji.text().strip(), "traduction": self.f_trad.text().strip(),
            "famille": self.f_fam.text().strip() or "Autre", "sens_exemple": self.f_sens.text().strip(),
        }
    
class ResponsiveGrid(QWidget):
    """Une grille qui s'adapte automatiquement à la largeur de la fenêtre."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.items = []
        self.grid = QGridLayout(self)
        self.grid.setSpacing(20) 
        self.grid.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

    def addWidget(self, widget):
        self.items.append(widget)
        self.relayout()

    def clear(self):
        self.items.clear()
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget(): item.widget().deleteLater()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.relayout()

    def relayout(self):
        if not self.items: return
        
        # On regarde la largeur de la fenêtre (ou du scroll parent)
        aw = self.parentWidget().width() if self.parentWidget() else self.width()
        
        # Sécurité au lancement : si la fenêtre n'est pas encore dessinée (aw < 100),
        # on force 3 colonnes pour éviter le bug du "1 seul deck empilé".
        if aw < 100:
            cols = 3
        else:
            # 320 (largeur animation) + 20 (espacement) = 340
            cols = max(1, aw // 340) 
        
        for i, widget in enumerate(self.items):
            self.grid.removeWidget(widget)
            self.grid.addWidget(widget, i // cols, i % cols)

from PyQt6.QtCore import QVariantAnimation, pyqtProperty

class FannedDeckWidget(QWidget):
    """Dessine un effet de cartes empilées s'ouvrant en éventail au survol."""
    def __init__(self, is_library=False, is_favorite=False, card_count=0, parent=None):
        super().__init__(parent)
        self.setFixedSize(320, 270)
        self.is_library = is_library
        self.is_favorite = is_favorite
        self.card_count = card_count
        
        # --- NOUVEAU : Paramètres d'animation ---
        self._fan_progress = 0.0  # 0.0 = fermé, 1.0 = ouvert max
        
        self.anim = QVariantAnimation(self)
        self.anim.setDuration(250)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.valueChanged.connect(self._update_progress)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)

    # --- Propriété pour l'animation ---
    def _update_progress(self, value):
        self._fan_progress = value
        self.update() # Force le redessin à chaque frame

    # --- Événements de survol (Hover) ---
    def enterEvent(self, event):
        super().enterEvent(event)
        self.anim.stop()
        self.anim.setStartValue(self._fan_progress)
        self.anim.setEndValue(1.0)
        self.anim.start()

    def leaveEvent(self, event):
        super().leaveEvent(event)
        self.anim.stop()
        self.anim.setStartValue(self._fan_progress)
        self.anim.setEndValue(0.0) 
        self.anim.start()

    # --- Le dessin (mis à jour avec l'animation) ---
    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        card_w, card_h = 210, 190 
        cx, cy = (w - card_w) // 2, 35 
        
        pivot_x, pivot_y = w / 2, h + 120 

        # Angles maxibles (éventail ouvert à 100%)
        if self.card_count <= 50:
            target_angles = [-4, 4, 0] 
        elif self.card_count <= 200:
            target_angles = [-6, 6, -3, 3, 0] 
        else:
            target_angles = [-8, 8, -5, 5, -2, 2, 0] 

        current_angles = [angle * self._fan_progress for angle in target_angles]

        def draw_card(angle, bg_color, border_color):
            p.save()
            p.translate(pivot_x, pivot_y)
            p.rotate(angle)
            p.translate(-pivot_x, -pivot_y)
            p.setBrush(QColor(bg_color))
            p.setPen(QPen(QColor(border_color), 1.5))
            p.drawRoundedRect(cx, cy, card_w, card_h, 12, 12)
            p.restore()

        if self.is_favorite:
            border_front = "#f5d76e"   # jaune pastel favori
        elif self.is_library:
            border_front = ACCENT2
        else:
            border_front = "#5c5c7a"
        
        # On dessine avec les angles actuellement animés
        for i, angle in enumerate(current_angles):
            if i == len(current_angles) - 1:
                draw_card(angle, BG2, border_front)
            else:
                bg = "#15152a" if i % 2 == 0 else "#1a1a30"
                draw_card(angle, bg, "#252540")

        p.end()

class SetLevelDialog(QDialog):
    """Dialogue pour modifier manuellement le niveau de maîtrise d'un mot."""
    def __init__(self, word_id: int, current_level: int, parent=None):
        super().__init__(parent)
        self.word_id = word_id
        self.current_level = current_level
        self.setWindowTitle("Niveau de maîtrise")
        self.setModal(True)
        self.setMinimumWidth(380)
        self.setStyleSheet(f"QDialog {{ background:{BG2}; border:1px solid #252540; border-radius:16px; }}")

        lay = QVBoxLayout(self)
        lay.setSpacing(16)
        lay.setContentsMargins(28, 24, 28, 24)

        # Titre
        title = QLabel("✏️  Modifier le niveau de maîtrise")
        title.setStyleSheet(f"font-size:16px; font-weight:bold; color:{ACCENT};")
        lay.addWidget(title)

        # Niveau actuel
        self._level = current_level
        self._lbl = QLabel()
        self._lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._lbl.setStyleSheet("font-size:15px;")
        lay.addWidget(self._lbl)

        # Boutons +/- et affichage niveau
        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(12)

        self._minus_btn = QPushButton("▼")
        self._minus_btn.setFixedSize(44, 44)
        self._minus_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._minus_btn.setStyleSheet(f"background:{RED}33; color:{RED}; font-size:18px; border-radius:8px; font-weight:bold;")
        self._minus_btn.clicked.connect(self._decrement)
        ctrl_row.addWidget(self._minus_btn)

        self._level_box = QLabel()
        self._level_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._level_box.setFixedSize(120, 44)
        self._level_box.setStyleSheet(f"font-size:22px; font-weight:bold; border-radius:8px; border:1px solid #252540;")
        ctrl_row.addWidget(self._level_box)

        self._plus_btn = QPushButton("▲")
        self._plus_btn.setFixedSize(44, 44)
        self._plus_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._plus_btn.setStyleSheet(f"background:{GREEN}33; color:{GREEN}; font-size:18px; border-radius:8px; font-weight:bold;")
        self._plus_btn.clicked.connect(self._increment)
        ctrl_row.addWidget(self._plus_btn)

        lay.addLayout(ctrl_row)

        # Boutons OK / Annuler
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel = QPushButton("  Annuler  ")
        cancel.setStyleSheet(f"background:{BG3}; padding:10px 24px; border-radius:8px;")
        cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel.clicked.connect(self.reject)
        btn_row.addWidget(cancel)
        ok = accent_btn("  Appliquer  ", ACCENT2)
        ok.clicked.connect(self._apply)
        btn_row.addWidget(ok)
        lay.addLayout(btn_row)

        self._refresh_display()

    def _refresh_display(self):
        color = LEVEL_COLORS[self._level]
        name  = db.LEVEL_NAMES[self._level]
        self._lbl.setText(f"Niveau actuel : <b style='color:{LEVEL_COLORS[self.current_level]}'>{db.LEVEL_NAMES[self.current_level]}</b>")
        self._level_box.setText(f"{self._level}")
        self._level_box.setStyleSheet(
            f"font-size:22px; font-weight:bold; border-radius:8px; "
            f"border:2px solid {color}; color:{color}; background:{color}22;"
        )
        self._minus_btn.setEnabled(self._level > 0)
        self._plus_btn.setEnabled(self._level < 5)

    def _increment(self):
        if self._level < 5:
            self._level += 1
            self._refresh_display()

    def _decrement(self):
        if self._level > 0:
            self._level -= 1
            self._refresh_display()

    def _set_level(self, lvl: int):
        self._level = lvl
        self._refresh_display()

    def _apply(self):
        db.set_word_level(self.word_id, self._level)
        self.accept()

class DecksWidget(QWidget):
    """Onglet Decks — vue grille de decks + vue liste de cartes."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.stack = QStackedWidget()
        lay = QVBoxLayout(self); lay.setContentsMargins(0,0,0,0)
        lay.addWidget(self.stack)
        self._build_deck_list()
        self._build_card_list()
        self.stack.setCurrentIndex(0)

        sc_search = QShortcut(QKeySequence("Ctrl+F"), self)
        sc_search.activated.connect(self._focus_search)

    def _focus_search(self):
        if self.stack.currentIndex() == 1:
            self.search.setFocus()
            self.search.selectAll()
        else:
            self.deck_search.setFocus()
            self.deck_search.selectAll()

    def _build_deck_list(self):
        w = QWidget()
        root = QVBoxLayout(w)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(14)

        tr = QHBoxLayout()
        t = QLabel("📦  Mes Decks")
        t.setObjectName("title")
        tr.addWidget(t)
        tr.addStretch()
        self.deck_search = QLineEdit()
        self.deck_search.setPlaceholderText("🔍  Rechercher un deck…")
        self.deck_search.setMinimumWidth(220)
        self.deck_search.textChanged.connect(self.refresh)
        tr.addWidget(self.deck_search)
        btn_new = accent_btn("＋  Nouveau deck", ACCENT2)
        btn_new.clicked.connect(self._new_deck)
        tr.addWidget(btn_new)
        root.addLayout(tr)
        root.addWidget(h_sep())
        self.deck_scroll = QScrollArea()
        self.deck_scroll.setWidgetResizable(True)
        self.deck_scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        self.deck_grid = ResponsiveGrid()
        self.deck_grid.setStyleSheet("background:transparent;")
        self.deck_scroll.setWidget(self.deck_grid) 

        root.addWidget(self.deck_scroll)
        self.stack.addWidget(w)

    def _build_card_list(self):
        w = QWidget(); root = QVBoxLayout(w)
        root.setContentsMargins(16,16,16,16); root.setSpacing(10)

        tr = QHBoxLayout()
        back = QPushButton("←  Retour aux decks")
        back.setCursor(Qt.CursorShape.PointingHandCursor)
        back.setStyleSheet(f"font-size:14px; font-weight:bold; padding:8px 16px; border-radius:8px;")
        back.clicked.connect(lambda: (self.refresh(), self.stack.setCurrentIndex(0)))
        tr.addWidget(back)
        self.deck_title = QLabel(""); self.deck_title.setObjectName("title")
        tr.addWidget(self.deck_title); tr.addStretch()
        btn_add = accent_btn("＋  Ajouter une carte", ACCENT2)
        btn_add.clicked.connect(self._add_card); tr.addWidget(btn_add)
        btn_exp = QPushButton("📤  Exporter")
        btn_exp.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_exp.setStyleSheet(f"padding:8px 16px; border-radius:8px;")
        btn_exp.clicked.connect(self._export_deck)
        tr.addWidget(btn_exp)
        root.addLayout(tr); root.addWidget(h_sep())

        # Barre filtres
        bar = QHBoxLayout(); bar.setSpacing(8)
        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍  Kana, kanji, traduction…")
        self.search.setMinimumWidth(240)
        self.search.textChanged.connect(self._refresh_cards)
        bar.addWidget(self.search, 2)
        self.fam_cb = QComboBox(); self.fam_cb.setMinimumWidth(150)
        self.fam_cb.currentTextChanged.connect(self._refresh_cards)
        bar.addWidget(self.fam_cb, 1)
        self.level_cb = QComboBox()
        self.level_cb.addItem("Tous les niveaux")
        for lvl, name in db.LEVEL_NAMES.items():
            self.level_cb.addItem(f"Niv. {lvl} — {name}", lvl)
        self.level_cb.currentIndexChanged.connect(self._refresh_cards)
        bar.addWidget(self.level_cb, 1)
        self.focus_chk = QCheckBox("⭐ Focus")
        self.focus_chk.stateChanged.connect(self._refresh_cards)
        bar.addWidget(self.focus_chk)
        self.count_lbl = QLabel("")
        self.count_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;")
        bar.addWidget(self.count_lbl)
        root.addLayout(bar)

        # Actions en masse
        mass_bar = QHBoxLayout(); mass_bar.setSpacing(8)
        self.sel_all_chk = QCheckBox("Tout sélectionner")
        self.sel_all_chk.stateChanged.connect(self._toggle_all)
        mass_bar.addWidget(self.sel_all_chk)

        btn_del_sel = accent_btn("🗑  Supprimer sélection", RED)
        btn_del_sel.setStyleSheet(f"QPushButton {{ background:{RED}33; color:{RED}; font-size:13px; font-weight:bold; padding:6px 14px; border:1px solid {RED}; border-radius:7px; }} QPushButton:hover {{ background:{RED}; color:#fff; }}")
        btn_del_sel.clicked.connect(self._delete_selected)
        mass_bar.addWidget(btn_del_sel)

        btn_move = accent_btn("📦→ Transférer", ACCENT2)
        btn_move.setStyleSheet(f"QPushButton {{ background:{ACCENT2}33; color:{ACCENT2}; font-size:13px; font-weight:bold; padding:6px 14px; border:1px solid {ACCENT2}; border-radius:7px; }} QPushButton:hover {{ background:{ACCENT2}; color:#fff; }}")
        btn_move.clicked.connect(self._transfer_selected)
        mass_bar.addWidget(btn_move)

        btn_focus = accent_btn("⭐ Focus", "#ffd700")
        btn_focus.setStyleSheet(f"QPushButton {{ color:#ffd700; font-size:13px; font-weight:bold; padding:6px 14px; border:1px solid #ffd700; border-radius:7px; }} QPushButton:hover {{ background:#ffd700; color:#1a1a2e; }}")
        btn_focus.clicked.connect(self._toggle_focus_selected)
        mass_bar.addWidget(btn_focus)

        btn_lvl = accent_btn("⚡ Maitrise", ORANGE)
        btn_lvl.setStyleSheet(f"QPushButton {{ color:{ORANGE}; font-size:13px; font-weight:bold; padding:6px 14px; border:1px solid {ORANGE}; border-radius:7px; }} QPushButton:hover {{ background:{ORANGE}; color:#fff; }}")
        btn_lvl.clicked.connect(self._set_level_selected)
        mass_bar.addWidget(btn_lvl)

        mass_bar.addStretch()
        root.addLayout(mass_bar)

        # Table
        self.table = QTableWidget(); self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels(["☐","Kana","Kanji","Romaji","Traduction","Famille","Niveau","⭐","Actions"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)
        hh.setSectionResizeMode(8, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setColumnWidth(0, 37) 
        self.table.setColumnWidth(7, 32)
        self.table.setSortingEnabled(True)
        root.addWidget(self.table)
        self.table.cellDoubleClicked.connect(self._on_row_double_click)
        self.stack.addWidget(w)
        self._current_deck_id = None

    def refresh(self):
        if self.stack.currentIndex() == 1 and self._current_deck_id is not None:
            self._refresh_cards()

        self.deck_grid.clear()
        self.deck_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        decks = db.get_decks()
        query = self.deck_search.text().strip().lower()
        if query:
            decks = [d for d in decks if query in d["name"].lower()]
        if not decks:
            empty_container = QWidget()
            main_v_lay = QVBoxLayout(empty_container)
            h_centering_lay = QHBoxLayout()
            empty_lbl = QLabel("Aucun deck.\nImportez des cartes ou ajoutez un deck depuis la bibliothèque !")
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:16px; font-weight: bold;")
            h_centering_lay.addStretch()
            h_centering_lay.addWidget(empty_lbl)
            h_centering_lay.addStretch()
            main_v_lay.addStretch() 
            main_v_lay.addLayout(h_centering_lay)
            main_v_lay.addStretch()
            self.deck_grid.addWidget(empty_container)
        else:
            for d in decks:
                is_lib  = bool(d.get("is_library"))
                is_fav  = bool(d.get("is_favorite"))
                fan_card = FannedDeckWidget(is_library=is_lib, is_favorite=is_fav, card_count=d['card_count'])

                content = QWidget(fan_card)
                content.setGeometry(55, 35, 210, 190)
                cl = QVBoxLayout(content)
                cl.setSpacing(6)
                cl.setContentsMargins(16, 16, 16, 16)

                # ── Ligne titre + étoile favori ──
                title_row = QHBoxLayout()
                title_row.setSpacing(4)

                # ── Titre ──
                name = QLabel(d["name"])
                name.setStyleSheet("font-size:18px; font-weight:bold; color:#fff;")
                name.setWordWrap(True)

                # ── Étoile favori positionnée en absolu en haut à droite ──
                btn_fav = QPushButton("★" if is_fav else "☆", fan_card)
                btn_fav.setFixedSize(24, 24)
                btn_fav.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_fav.setToolTip("Retirer des favoris" if is_fav else "Ajouter aux favoris")
                btn_fav.setStyleSheet(
                    f"background:transparent; color:#f5d76e; "
                    f"font-size:16px; border:none; padding:0;"
                )
                btn_fav.move(55 + 210 - 24 - 8, 35 + 8)  # 55=offset X de content, 35=offset Y
                btn_fav.raise_()
                btn_fav.clicked.connect(lambda _, did=d["id"]: (db.toggle_favorite_deck(did), self.refresh()))

                cl.addWidget(name)

                

                count = QLabel(f"📄 {d['card_count']} cartes")
                count.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;")

                lib_badge = QLabel("📚 Bibliothèque") if is_lib else None
                if lib_badge:
                    lib_badge.setStyleSheet(f"font-size:12px; color:{ACCENT2}; font-weight:bold;")

                cl.addLayout(title_row)   # ← title_row au lieu de addWidget(name)
                cl.addWidget(count)
                if lib_badge: cl.addWidget(lib_badge)
                cl.addStretch()

                br = QHBoxLayout()
                btn_open = QPushButton("Ouvrir")
                btn_open.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_open.setStyleSheet(f"background:{ACCENT2}22; color:{ACCENT2}; font-weight:bold; border:1px solid {ACCENT2}; border-radius:6px; padding:8px 14px; font-size:14px;")
                btn_open.clicked.connect(lambda _, did=d["id"], dn=d["name"]: self._open_deck(did, dn))

                # --- BOUTONS RÉPARÉS ---
                btn_rename = QPushButton("✎")
                btn_rename.setFixedSize(34, 34)
                btn_rename.setToolTip("Renommer le deck")
                btn_rename.setCursor(Qt.CursorShape.PointingHandCursor)
                # L'astuce magique est ici : "padding: 0;"
                btn_rename.setStyleSheet(f"background:{BG4}; color:#ffffff; font-size:16px; border-radius:6px; padding: 0;")
                btn_rename.clicked.connect(lambda _, did=d["id"]: self._rename_deck(did))

                btn_del = QPushButton("X") 
                btn_del.setFixedSize(34, 34)
                btn_del.setToolTip("Supprimer le deck")
                btn_del.setCursor(Qt.CursorShape.PointingHandCursor)
                # Pareil ici, on annule le padding global
                btn_del.setStyleSheet(f"background:#3a0d0d; color:{RED}; font-size:16px; border-radius:6px; padding: 0;")
                btn_del.clicked.connect(lambda _, did=d["id"], dn=d["name"]: self._del_deck(did, dn))
                # --------------------------------------

                br.addWidget(btn_open)
                br.addStretch()
                br.addWidget(btn_rename)
                br.addWidget(btn_del)
                cl.addLayout(br)

                self.deck_grid.addWidget(fan_card)

            # --- AJOUT CRUCIAL : Forcer l'affichage une milliseconde après le chargement ---
            # Ça corrige définitivement le bug du "1 seul deck au démarrage" !
            QTimer.singleShot(10, self.deck_grid.relayout)

    def _new_deck(self):
        d = InputDialog("Nouveau Deck", "Nom du deck :", parent=self)
        if d.exec() == QDialog.DialogCode.Accepted:
            db.create_deck(d.value()); self.refresh()

    def _rename_deck(self, did):
        dk = db.get_deck_by_id(did)
        if not dk: return
        d = InputDialog("Renommer", "Nouveau nom :", dk["name"], self)
        if d.exec() == QDialog.DialogCode.Accepted:
            db.rename_deck(did, d.value()); self.refresh()

    def _del_deck(self, did, name):
        if GakuDialog.ask(self, "Supprimer ?", f"Supprimer le deck «{name}» et toutes ses cartes ?"):
            db.delete_deck(did); self.refresh()
            Toast.show_toast(self, f"✓ Deck « {name} » supprimé", RED)

    def _open_deck(self, did, name):
        self._current_deck_id = did
        self.deck_title.setText(f"📦  {name}")
        self.fam_cb.clear(); self.fam_cb.addItem("Toutes les familles")
        for f in db.get_familles(did): self.fam_cb.addItem(f)
        self._refresh_cards()
        self.stack.setCurrentIndex(1)

    def _refresh_cards(self):
        did = self._current_deck_id
        fam = self.fam_cb.currentText()
        fam = None if fam.startswith("Toutes") else fam
        search = self.search.text().strip() or None
        lvl = self.level_cb.itemData(self.level_cb.currentIndex()) if self.level_cb.currentIndex() > 0 else None
        focus = self.focus_chk.isChecked()
        words = db.get_all_words(deck_id=did, famille=fam, search=search, level=lvl, focus_only=focus)
        
        self.count_lbl.setText(f"{len(words)} mot(s)")
        
        # On désactive le tri pendant le remplissage pour éviter les bugs
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(words))

        for r, w in enumerate(words):
            self.table.setRowHeight(r, 42)
            lvl_c = LEVEL_COLORS[min(w["niveau_maitrise"], 5)]

            # Checkbox (marges à 0 pour éviter d'être rogné)
            chk_w = QWidget(); chk_l = QHBoxLayout(chk_w)
            chk_l.setContentsMargins(0,0,0,0)
            chk = QCheckBox(); chk.setStyleSheet("background:transparent;")
            chk_l.addWidget(chk, alignment=Qt.AlignmentFlag.AlignCenter)
            self.table.setCellWidget(r, 0, chk_w)

            # On crée l'item Kana et on cache l'ID du mot dedans pour le retrouver peu importe le tri
            kana_text = str(w.get("kana", "") or "")
            try:
                date_ajout = datetime.fromisoformat(w.get("date_ajout", ""))
                is_recent = (datetime.now() - date_ajout) < timedelta(hours=48)
            except (ValueError, TypeError):
                is_recent = False
            if is_recent:
                kana_text = f"🆕 {kana_text}"
            kana_item = QTableWidgetItem(kana_text)
            kana_item.setFlags(kana_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            kana_item.setData(Qt.ItemDataRole.UserRole, w["id"])
            if is_recent:
                kana_item.setToolTip("Ajouté récemment")
            self.table.setItem(r, 1, kana_item)

            # Reste des colonnes
            for c, key in enumerate(["kanji","romaji","traduction","famille"], 2):
                item = QTableWidgetItem(str(w.get(key, "") or ""))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(r, c, item)

            lvl_item = QTableWidgetItem(f" {w['niveau_maitrise']} — {db.LEVEL_NAMES[w['niveau_maitrise']]}")
            lvl_item.setForeground(QColor(lvl_c))
            lvl_item.setFlags(lvl_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(r, 6, lvl_item)

            focus_item = QTableWidgetItem("⭐" if w.get("focus") else "")
            focus_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            focus_item.setFlags(focus_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(r, 7, focus_item)

            # Actions
            aw = QWidget(); al = QHBoxLayout(aw)
            al.setContentsMargins(4,2,4,2); al.setSpacing(4)

            def mk_edit(wid):
                def f():
                    word_data = db.get_word_by_id(wid)
                    dlg = EditWordDialog(word_data, self)
                    if dlg.exec() == QDialog.DialogCode.Accepted:
                        v = dlg.values()
                        db.update_word(wid, v["kana"],v["traduction"],v["kanji"],v["romaji"],v["famille"],v["sens_exemple"])
                        self._refresh_cards()
                return f

            def mk_focus(wid):
                def f(): db.toggle_focus(wid); self._refresh_cards()
                return f

            def mk_reset(wid):
                def f(): db.set_word_level(wid,0); self._refresh_cards()
                return f

            def mk_set_level(wid, cur_lvl):
                def f():
                    dlg = SetLevelDialog(wid, cur_lvl, self)
                    if dlg.exec() == QDialog.DialogCode.Accepted:
                        self._refresh_cards()
                return f

            def mk_delete(wid):
                def f():
                    if GakuDialog.ask(self, "Supprimer ?", "Supprimer définitivement cette carte ?"):
                        db.delete_word(wid); self._refresh_cards()
                        Toast.show_toast(self, "✓ Mot supprimé du deck", RED)
                return f

            def mk_tts(wid):
                def f():
                    if hasattr(self, 'tts_thread') and self.tts_thread and self.tts_thread.isRunning(): return
                    w2 = db.get_word_by_id(wid)
                    text = w2["kana"] or w2.get("kanji","") if w2 else ""
                    if text:
                        self.tts_thread = TTSThread(text, tts_vol())
                        self.tts_thread.start()
                return f

            for label, tooltip, func, col in [
                ("⭐", "Toggle Focus", mk_focus(w["id"]), "#2a2a4a"),
                ("↩", "Réinitialiser niveau", mk_reset(w["id"]), RED+"33"),
                ("⚡", "Modifier le niveau de maîtrise", mk_set_level(w["id"], w["niveau_maitrise"]), ORANGE+"33"),
                ("🔊", "Écouter", mk_tts(w["id"]), BG3),
                ("✕", "Supprimer", mk_delete(w["id"]), "#3a0d0d"),
            ]:
                b = QPushButton(label)
                b.setFixedSize(28, 28)
                b.setToolTip(tooltip)
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.setStyleSheet(f"background:{col}; font-size:13px; border-radius:6px; padding:0;")
                b.clicked.connect(func)
                al.addWidget(b)

            self.table.setCellWidget(r, 8, aw)
            
        # On réactive le tri une fois que toutes les cartes sont placées
        self.table.setSortingEnabled(True)
    
    def _on_row_double_click(self, row, col):
        if col in (0, 7, 8):
            return
        item = self.table.item(row, 1)
        if not item: return
        wid = item.data(Qt.ItemDataRole.UserRole)
        if wid is None: return
        word_data = db.get_word_by_id(wid)
        dlg = EditWordDialog(word_data, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            v = dlg.values()
            if not confirm_if_similar(self, self._current_deck_id, v["kana"], v["kanji"], v["romaji"], v["traduction"], exclude_id=wid):
                return
            db.update_word(wid, v["kana"], v["traduction"], v["kanji"], v["romaji"], v["famille"], v["sens_exemple"])
            self._refresh_cards()

    def _add_card(self):
        dlg = EditWordDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            v = dlg.values()
            if not confirm_if_similar(self, self._current_deck_id, v["kana"], v["kanji"], v["romaji"], v["traduction"]):
                return
            db.add_word(v["kana"],v["traduction"],v["kanji"],v["romaji"],v["famille"],v["sens_exemple"], self._current_deck_id)
            self._refresh_cards()
            Toast.show_toast(self, f"✓ Mot ajouté ✓")

    def _get_selected_ids(self):
        ids = []
        for r in range(self.table.rowCount()):
            cw = self.table.cellWidget(r, 0)
            if cw:
                chk = cw.findChild(QCheckBox)
                if chk and chk.isChecked():
                    item = self.table.item(r, 1)
                    if item:
                        ids.append(item.data(Qt.ItemDataRole.UserRole))
        return ids

    def _toggle_all(self, state):
        for r in range(self.table.rowCount()):
            cw = self.table.cellWidget(r, 0)
            if cw:
                chk = cw.findChild(QCheckBox)
                if chk: chk.setChecked(bool(state))

    def _delete_selected(self):
        ids = self._get_selected_ids()
        if not ids: return
        if GakuDialog.ask(self, "Supprimer", f"Supprimer {len(ids)} carte(s) sélectionnée(s) ?"):
            n = len(ids)
            db.delete_words(ids); self._refresh_cards()
            Toast.show_toast(self, f"✓ {n} mot{'s' if n > 1 else ''} supprimé{'s' if n > 1 else ''} du deck", RED)

    def _transfer_selected(self):
        ids = self._get_selected_ids()
        if not ids: return
        decks = db.get_decks()
        other = [d for d in decks if d["id"] != self._current_deck_id]
        if not other:
            GakuDialog.warn(self, "Aucun deck", "Créez d'abord un autre deck."); return

        dlg = QDialog(self); dlg.setWindowTitle("Transférer")
        dlg.setModal(True); dlg.setMinimumWidth(380)
        dlg.setStyleSheet(f"QDialog {{ background:{BG2}; }}")
        ll = QVBoxLayout(dlg); ll.setSpacing(14); ll.setContentsMargins(24,20,24,20)
        ll.addWidget(QLabel(f"Transférer {len(ids)} carte(s) vers :"))
        cb = QComboBox()
        for d in other: cb.addItem(d["name"], d["id"])
        ll.addWidget(cb)
        copy_chk = QCheckBox("Copier (garder l'original dans le deck actuel)")
        ll.addWidget(copy_chk)
        br = QHBoxLayout(); br.addStretch()
        cancel = QPushButton("  Annuler  "); cancel.clicked.connect(dlg.reject); br.addWidget(cancel)
        ok = accent_btn("  Transférer  ", GREEN); ok.clicked.connect(dlg.accept); br.addWidget(ok)
        ll.addLayout(br)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            target_id = cb.currentData()
            is_copy = copy_chk.isChecked()
            target_name = cb.currentText()

            # Vérification des doublons dans le deck cible
            all_matches = []
            for wid in ids:
                w = db.get_word_by_id(wid)
                if not w: continue
                m = db.find_similar_words(target_id, w["kana"], w["kanji"], w["romaji"], w["traduction"])
                if m:
                    all_matches.append((w, m))

            if all_matches:
                preview = "\n".join(
                    f"• « {src['kana']} ({src['traduction']}) » ressemble à « {m[0]['kana']} ({m[0]['traduction']}) »"
                    for src, m in all_matches[:5]
                )
                extra = f"\n… et {len(all_matches)-5} autre(s)" if len(all_matches) > 5 else ""
                proceed = GakuDialog.ask(
                    self, "Mots similaires détectés",
                    f"{len(all_matches)} mot(s) à transférer ressemblent à des mots déjà présents dans le deck cible :\n\n"
                    f"{preview}{extra}\n\nVoulez-vous vraiment continuer ?"
                )
                if not proceed:
                    return

            n = len(ids)
            db.transfer_words(ids, target_id, is_copy)
            self._refresh_cards()
            action = "copié" if is_copy else "transféré"
            Toast.show_toast(self, f"✓ {n} mot{'s' if n > 1 else ''} {action}{'s' if n > 1 else ''} dans « {target_name} »", GREEN)
    
    def _toggle_focus_selected(self):
        ids = self._get_selected_ids()
        if not ids: return
        db.toggle_focus_bulk(ids)
        self._refresh_cards()

    def _set_level_selected(self):
        ids = self._get_selected_ids()
        if not ids: return

        dlg = QDialog(self); dlg.setWindowTitle("Modifier le niveau en masse")
        dlg.setModal(True); dlg.setMinimumWidth(400)
        dlg.setStyleSheet(f"QDialog {{ background:{BG2}; border:1px solid #252540; border-radius:16px; }}")

        lay = QVBoxLayout(dlg)
        lay.setSpacing(16); lay.setContentsMargins(28, 24, 28, 24)

        title = QLabel(f"⚡ Modifier le niveau de {len(ids)} carte(s)")
        title.setStyleSheet(f"font-size:16px; font-weight:bold; color:{ACCENT};")
        lay.addWidget(title)

        info = QLabel("Choisis le niveau à appliquer à toute la sélection :")
        info.setStyleSheet(f"font-size:13px; color:{TEXT_DIM};")
        lay.addWidget(info)

        row = QHBoxLayout(); row.setSpacing(6)
        chosen = {"level": None}
        btns = []
        for lvl in range(6):
            color = LEVEL_COLORS[lvl]
            b = QPushButton(str(lvl))
            b.setFixedSize(48, 40)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setToolTip(db.LEVEL_NAMES[lvl])
            b.setStyleSheet(f"background:{color}33; color:{color}; font-size:14px; font-weight:bold; border-radius:8px; border:1px solid {color}55;")
            def make_pick(l=lvl, btn=b):
                def f():
                    chosen["level"] = l
                    for other in btns:
                        c = LEVEL_COLORS[int(other.text())]
                        other.setStyleSheet(f"background:{c}33; color:{c}; font-size:14px; font-weight:bold; border-radius:8px; border:1px solid {c}55;")
                    btn.setStyleSheet(f"background:{color}; color:#fff; font-size:14px; font-weight:bold; border-radius:8px; border:2px solid #fff;")
                return f
            b.clicked.connect(make_pick())
            row.addWidget(b); btns.append(b)
        lay.addLayout(row)

        br = QHBoxLayout(); br.addStretch()
        cancel = QPushButton("  Annuler  ")
        cancel.setStyleSheet(f"background:{BG3}; padding:10px 24px; border-radius:8px;")
        cancel.clicked.connect(dlg.reject)
        br.addWidget(cancel)
        ok = accent_btn("  Appliquer  ", ACCENT2)
        ok.clicked.connect(dlg.accept)
        br.addWidget(ok)
        lay.addLayout(br)

        if dlg.exec() == QDialog.DialogCode.Accepted and chosen["level"] is not None:
            db.set_word_level_bulk(ids, chosen["level"])
            self._refresh_cards()

    def _export_deck(self):
        if not self._current_deck_id: return
        path, _ = QFileDialog.getSaveFileName(
            self, "Exporter le deck", str(Path.home()),
            "Gaku Deck (*.gaku.json);;CSV (*.csv)"
        )
        if not path: return
        if path.endswith(".csv"):
            n = db.export_deck_to_csv(self._current_deck_id, path)
        else:
            if not path.endswith(".json"): path += ".gaku.json"
            n = db.export_deck_to_json(self._current_deck_id, path)
        GakuDialog.info(self, "Export réussi", f"{n} cartes exportées vers :\n{Path(path).name}")

class CourseWidget(QWidget):
    """Onglet central regroupant tous les cours (Nombres, Grammaire...)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        
        self.tabs = QTabWidget()
        self.num_w = NumbersWidget()
        self.gram_w = GrammarWidget()
        
        self.tabs.addTab(self.num_w, "🔢  Les Nombres")
        self.tabs.addTab(self.gram_w, "📖  Grammaire & Conjugaison")
        
        lay.addWidget(self.tabs)

    def refresh(self):
        if hasattr(self.gram_w, 'refresh'):
            self.gram_w.refresh()

# ══════════════════════════════════════════════════════════════════════════════
# MODULE NUMÉROS (V3 — nouveau)
# ══════════════════════════════════════════════════════════════════════════════

class NumbersWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.stack = QStackedWidget()
        lay = QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.addWidget(self.stack)
        self._build_course(); self._build_quiz()
        self.stack.setCurrentIndex(0)

    def _build_course(self):
        w = QWidget(); root = QVBoxLayout(w)
        root.setContentsMargins(20,16,20,16); root.setSpacing(14)
        t = QLabel("🔢  Les Nombres Japonais"); t.setObjectName("title")
        root.addWidget(t); root.addWidget(h_sep())
        
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        
        center_w = QWidget(); center_lay = QHBoxLayout(center_w)
        
        from PyQt6.QtWidgets import QTextBrowser
        content = QTextBrowser()
        content.setOpenExternalLinks(True)
        content.setStyleSheet(f"background:transparent; border:none; font-family:'Segoe UI',Arial; font-size:16px; color:{TEXT};")
        
        # --- CODE HTML POUR UN AFFICHAGE PARFAIT EN 2 COLONNES ---
        html = f"""
        <table width="100%" cellspacing="0" cellpadding="10" border="0">
        <tr>
        <td width="45%" valign="top">
            <h2 style="color:{ACCENT2};">Chiffres de base (0-10)</h2>
            <table width="100%" border="1" cellspacing="0" cellpadding="8" style="border-collapse:collapse; border-color:#252540; background-color:{BG2};">
                <tr bgcolor="{BG3}"><th>Chiffre</th><th>Kana</th><th>Romaji</th></tr>
                <tr><td>0</td><td>ゼロ / れい</td><td>zero / rei</td></tr>
                <tr><td>1</td><td>いち</td><td>ichi</td></tr>
                <tr><td>2</td><td>に</td><td>ni</td></tr>
                <tr><td>3</td><td>さん</td><td>san</td></tr>
                <tr><td>4</td><td>し / よん</td><td>shi / yon</td></tr>
                <tr><td>5</td><td>ご</td><td>go</td></tr>
                <tr><td>6</td><td>ろく</td><td>roku</td></tr>
                <tr><td>7</td><td>しち / なな</td><td>shichi / nana</td></tr>
                <tr><td>8</td><td>はち</td><td>hachi</td></tr>
                <tr><td>9</td><td>きゅう / く</td><td>kyuu / ku</td></tr>
                <tr><td>10</td><td>じゅう</td><td>juu</td></tr>
            </table>
        </td>
        <td width="55%" valign="top">
            <h2 style="color:{ACCENT2};">Construction des nombres</h2>
            <ul style="line-height:1.6;">
                <li><b>11-19 :</b> じゅう + chiffre → じゅういち (11), じゅうに (12)...</li>
                <li><b>20-90 :</b> chiffre + じゅう → にじゅう (20), さんじゅう (30)...</li>
                <li><b>100 :</b> ひゃく (hyaku)</li>
                <li><b>1 000 :</b> せん (sen)</li>
                <li><b>10 000 :</b> まん (man)</li>
            </ul>
            <br>
            <h2 style="color:{GOLD};">⚠️ Exceptions de prononciation</h2>
            <ul style="line-height:1.6;">
                <li><b>300</b> = さんびゃく (sanbyaku) et non さんひゃく</li>
                <li><b>600</b> = ろっぴゃく (roppyaku)</li>
                <li><b>800</b> = はっぴゃく (happyaku)</li>
                <li><b>3000</b> = さんぜん (sanzen) et non さんせん</li>
                <li><b>8000</b> = はっせん (hassen)</li>
            </ul>
        </td>
        </tr>
        </table>
        """
        content.setHtml(html)
        content.setMaximumWidth(1100) 
        
        center_lay.addStretch()
        center_lay.addWidget(content, 8)
        center_lay.addStretch()
        
        scroll.setWidget(center_w); root.addWidget(scroll)
        
        btn = accent_btn("🎯  Lancer le Quiz Nombres", ACCENT2)
        btn.setFixedHeight(48)
        btn.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        root.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)
        self.stack.addWidget(w)


    def _build_quiz(self):
        w = QWidget(); root = QVBoxLayout(w)
        root.setSpacing(12); root.setContentsMargins(20,14,20,14)
        
        # --- TOP BAR ---
        top = QHBoxLayout()
        back = QPushButton("←  Retour au cours")
        back.setCursor(Qt.CursorShape.PointingHandCursor)
        back.setStyleSheet(f"""
            QPushButton {{ background: transparent; color: {TEXT_DIM}; border: 2px solid #2a2a4a; border-radius: 8px; font-weight: bold; padding: 8px 16px; font-size: 14px; }}
            QPushButton:hover {{ background: #2a2a4a; color: {TEXT}; border-color: {TEXT_DIM}; }}
        """)
        back.clicked.connect(self._back_to_course)
        top.addWidget(back)
        
        self.n_progress = QProgressBar(); self.n_progress.setFixedHeight(18)
        self.n_progress.setVisible(False) # Caché avant le démarrage
        top.addWidget(self.n_progress)
        
        self.n_score = QLabel("✓ 0  ✗ 0")
        self.n_score.setStyleSheet("font-size:15px; font-weight:bold;"); self.n_score.setFixedWidth(120)
        self.n_score.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)
        self.n_score.setVisible(False) # Caché avant le démarrage
        top.addWidget(self.n_score)
        root.addLayout(top)

        # --- ECRAN DE CONFIGURATION (Centré) ---
        self.n_setup_w = QWidget()
        setup_lay = QVBoxLayout(self.n_setup_w)
        setup_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        setup_card = card_frame()
        setup_card.setMinimumWidth(400)
        sc_lay = QFormLayout(setup_card)
        sc_lay.setContentsMargins(30,30,30,30)
        sc_lay.setSpacing(15)

        sc_title = QLabel("Paramètres du Quiz")
        sc_title.setStyleSheet(f"font-size:20px; font-weight:bold; color:{ACCENT2};")
        sc_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        setup_lay.addWidget(sc_title)
        setup_lay.addSpacing(15)

        self.n_dir = QComboBox(); self.n_dir.addItems(["Nombre → Japonais","Japonais → Nombre"])
        self.n_range = QComboBox(); self.n_range.addItems(["1-10","1-100","1-1000","1-9999"])
        self.n_input_mode = QComboBox(); self.n_input_mode.addItems(["✅ QCM", "✏️ Écriture (Chiffres)"])

        # Connexion pour griser la direction
        self.n_input_mode.currentIndexChanged.connect(self._on_num_mode_change)

        sc_lay.addRow(QLabel("Direction :"), self.n_dir)
        sc_lay.addRow(QLabel("Plage :"), self.n_range)
        sc_lay.addRow(QLabel("Mode :"), self.n_input_mode)

        setup_lay.addWidget(setup_card, alignment=Qt.AlignmentFlag.AlignCenter)
        setup_lay.addSpacing(25)

        n_start = accent_btn("▶  Démarrer", ACCENT2)
        n_start.setMinimumWidth(200)
        n_start.setFixedHeight(50)
        n_start.clicked.connect(self._start_num_quiz)
        setup_lay.addWidget(n_start, alignment=Qt.AlignmentFlag.AlignCenter)

        root.addWidget(self.n_setup_w)

        # --- ECRAN DU QUIZ (Caché au départ) ---
        self.n_quiz_w = QWidget()
        quiz_lay = QVBoxLayout(self.n_quiz_w)
        quiz_lay.setContentsMargins(0,0,0,0)

        self.n_card = card_frame(); self.n_card.setMinimumHeight(180)
        ncl = QVBoxLayout(self.n_card); ncl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.n_q = QLabel(""); self.n_q.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.n_q.setStyleSheet("font-size:52px; font-weight:bold; color:#fff;"); self.n_q.setWordWrap(True)
        ncl.addWidget(self.n_q) 
        self.n_q_romaji = QLabel("")
        self.n_q_romaji.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.n_q_romaji.setStyleSheet(f"font-size:22px; color:{TEXT_DIM}; font-style:italic;")
        ncl.addWidget(self.n_q_romaji)
        quiz_lay.addWidget(self.n_card)

        self.n_ans_w = QWidget(); nag = QGridLayout(self.n_ans_w); nag.setSpacing(10)
        self.n_btns = []
        for i in range(4):
            b = QPushButton(); b.setMinimumHeight(58); b.setStyleSheet(BTN_ANS)
            b.clicked.connect(lambda _, idx=i: self._num_answer(idx))
            nag.addWidget(b, i//2, i%2); self.n_btns.append(b)
        quiz_lay.addWidget(self.n_ans_w)

        self.n_write_w = QWidget()
        nwl = QVBoxLayout(self.n_write_w); nwl.setSpacing(8)
        self.n_write_input = QLineEdit()
        self.n_write_input.setPlaceholderText("Écrivez le chiffre (ex: 15)...")
        self.n_write_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.n_write_input.setStyleSheet("font-size:24px; padding:14px; border:2px solid #2a2a4a; border-radius:10px;")
        self.n_write_input.returnPressed.connect(self._num_write_answer)
        nwl.addWidget(self.n_write_input)
        self.n_btn_validate = accent_btn("✓ Valider", ACCENT2)
        self.n_btn_validate.clicked.connect(self._num_write_answer)
        nwl.addWidget(self.n_btn_validate, alignment=Qt.AlignmentFlag.AlignCenter)
        quiz_lay.addWidget(self.n_write_w)

        self.n_fb = QLabel(""); self.n_fb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.n_fb.setStyleSheet("font-size:14px;"); self.n_fb.setFixedHeight(30)
        quiz_lay.addWidget(self.n_fb)

        self.n_next = QPushButton("Suivant  →")
        self.n_next.setStyleSheet(f"background:{BG4}; font-size:15px; font-weight:bold; padding:10px 40px; border-radius:9px;")
        sp = self.n_next.sizePolicy(); sp.setRetainSizeWhenHidden(True); self.n_next.setSizePolicy(sp)
        self.n_next.setVisible(False)
        self.n_next.clicked.connect(self._next_num)
        quiz_lay.addWidget(self.n_next, alignment=Qt.AlignmentFlag.AlignCenter)
        quiz_lay.addStretch()

        root.addWidget(self.n_quiz_w)
        self.n_quiz_w.setVisible(False) # On cache le quiz au début

        self.stack.addWidget(w)
        self._n_queue = []; self._n_idx = 0; self._n_correct = 0; self._n_total = 0; self._n_cidx = -1

    def _on_num_mode_change(self):
        """Grise la sélection de direction si le mode 'Écriture' est activé."""
        if hasattr(self, 'n_input_mode') and hasattr(self, 'n_dir'):
            is_write_mode = (self.n_input_mode.currentIndex() == 1)
            self.n_dir.setEnabled(not is_write_mode)

    def _back_to_course(self):
        """Réinitialise l'affichage pour montrer l'écran de configuration au prochain lancement."""
        self.n_quiz_w.setVisible(False)
        self.n_setup_w.setVisible(True)
        self.n_progress.setVisible(False)
        self.n_score.setVisible(False)
        self.stack.setCurrentIndex(0)

    def _start_num_quiz(self):
        self.n_setup_w.setVisible(False)
        self.n_quiz_w.setVisible(True)
        self.n_progress.setVisible(True)
        self.n_score.setVisible(True)

        ranges = {"1-10":(1,10),"1-100":(1,100),"1-1000":(1,1000),"1-9999":(1,9999)}
        lo, hi = ranges[self.n_range.currentText()]
        q_count = 20
        range_size = hi - lo + 1
        max_freq = 1 if range_size >= q_count else (q_count // range_size) + 1

        self._n_queue = []
        attempts = 0
        
        while len(self._n_queue) < q_count and attempts < 1000:
            attempts += 1
            n = random.randint(lo, hi)
            if len(self._n_queue) > 0 and self._n_queue[-1] == n:
                continue
            if self._n_queue.count(n) >= max_freq:
                continue
            self._n_queue.append(n)
            attempts = 0 
        self._n_idx = 0; self._n_correct = 0; self._n_total = 0
        self.n_progress.setRange(0, 20); self.n_progress.setValue(0)
        self._show_num()

    def _show_num(self):
        if self._n_idx >= len(self._n_queue):
            pct = round(self._n_correct / self._n_total * 100) if self._n_total else 0
            GakuDialog.info(self, "Quiz Nombres terminé", f"Score : {self._n_correct}/{self._n_total} ({pct}%)")
            self._back_to_course()
            return
        
        n = self._n_queue[self._n_idx]
        kana, romaji = nd.number_to_japanese(n)
        
        is_write = (self.n_input_mode.currentIndex() == 1)
        reverse = True if is_write else (self.n_dir.currentIndex() == 1)
        
        if reverse:
            self.n_q.setText(kana)
            self.n_q.setStyleSheet("font-size:42px; font-weight:bold; color:#fff;")
            self.n_q_romaji.setText(romaji)
            self.n_q_romaji.setVisible(True)
        else:
            self.n_q.setText(str(n))
            self.n_q.setStyleSheet("font-size:52px; font-weight:bold; color:#fff;")
            self.n_q_romaji.setVisible(False)
            
        self.correct_num_str = str(n) # Mémorise la bonne réponse
        self.n_ans_w.setVisible(not is_write)
        self.n_write_w.setVisible(is_write)

        if is_write:
            self.n_write_input.clear()
            self.n_write_input.setEnabled(True)
            self.n_btn_validate.setEnabled(True)
            self.n_write_input.setStyleSheet("font-size:24px; padding:14px; border:2px solid #2a2a4a; border-radius:10px;")
            QTimer.singleShot(100, self.n_write_input.setFocus)
        else:
            correct_ans = str(n) if reverse else romaji
            ranges = {"1-10":(1,10),"1-100":(1,100),"1-1000":(1,1000),"1-9999":(1,9999)}
            lo, hi = ranges[self.n_range.currentText()]
            wrongs = set()
            while len(wrongs) < 3:
                wn = random.randint(lo, hi)
                if wn != n:
                    wk, wr = nd.number_to_japanese(wn)
                    wrongs.add(str(wn) if reverse else wr)
            choices = [correct_ans] + list(wrongs)
            random.shuffle(choices)
            self._n_cidx = choices.index(correct_ans)
            for btn, c in zip(self.n_btns, choices):
                btn.setText(c); btn.setEnabled(True); btn.setStyleSheet(BTN_ANS)
                
        self.n_fb.setText(""); self.n_next.setVisible(False)
        self.n_progress.setValue(self._n_idx)

    def _num_write_answer(self):
        typed = self.n_write_input.text().strip()
        if not typed: return
        self.n_write_input.setEnabled(False); self.n_btn_validate.setEnabled(False)
        
        ok = (typed == self.correct_num_str)
        self._n_total += 1
        if ok: self._n_correct += 1

        n = self._n_queue[self._n_idx]
        kana, romaji = nd.number_to_japanese(n)

        col = GREEN if ok else RED
        self.n_write_input.setStyleSheet(f"font-size:24px; padding:14px; border:2px solid {col}; border-radius:10px;")
        self.n_fb.setText(f"{'✅' if ok else '❌'}  {n} = {kana} ({romaji})")
        self.n_fb.setStyleSheet(f"font-size:14px; color:{GREEN if ok else RED};")
        self.n_score.setText(f"✓ {self._n_correct}  ✗ {self._n_total - self._n_correct}")
        self.n_next.setVisible(True)
        if auto_tts():
            expected_idx = self._n_idx
            delay = 1000 if ok else 1200
            QTimer.singleShot(delay, lambda c=expected_idx: self._play_tts_safe(c))
        if sfx_enabled(): play_sfx("correct" if ok else "wrong", sfx_vol())

    def _num_answer(self, idx):
        ok = (idx == self._n_cidx); self._n_total += 1
        if ok: self._n_correct += 1
        for i, btn in enumerate(self.n_btns):
            btn.setEnabled(False)
            if i == self._n_cidx: btn.setStyleSheet(BTN_ANS_OK)
            elif i == idx and not ok: btn.setStyleSheet(BTN_ANS_FAIL)
        n = self._n_queue[self._n_idx]; kana, romaji = nd.number_to_japanese(n)
        self.n_fb.setText(f"{'✅' if ok else '❌'}  {n} = {kana} ({romaji})")
        self.n_fb.setStyleSheet(f"font-size:13px; color:{GREEN if ok else RED};")
        self.n_score.setText(f"✓ {self._n_correct}  ✗ {self._n_total - self._n_correct}")
        self.n_next.setVisible(True)
        if auto_tts():
            expected_idx = self._n_idx
            delay = 1000 if ok else 1200
            QTimer.singleShot(delay, lambda c=expected_idx: self._play_tts_safe(c))
        if sfx_enabled(): play_sfx("correct" if ok else "wrong", sfx_vol())

    def _next_num(self):
        self._n_idx += 1; self._show_num()

    def _play_tts(self):
        """Joue le son TTS du chiffre actuel."""
        if self._n_idx >= len(self._n_queue): return
        n = self._n_queue[self._n_idx]
        kana, _ = nd.number_to_japanese(n)
        
        # Sécurité pour ne pas lancer 2 audios en même temps
        if not kana or (hasattr(self, '_tts_thread') and self._tts_thread and self._tts_thread.isRunning()): 
            return
            
        self._tts_thread = TTSThread(kana, tts_vol())
        self._tts_thread.start()

    def _play_tts_safe(self, expected_idx):
        """Joue le TTS uniquement si l'utilisateur n'a pas déjà cliqué sur Suivant."""
        if self._n_idx == expected_idx:
            self._play_tts()


# ══════════════════════════════════════════════════════════════════════════════
# MODULE GRAMMAIRE & CONJUGAISON (V3 — nouveau)
# ══════════════════════════════════════════════════════════════════════════════

class GrammarWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.stack = QStackedWidget()
        lay = QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.addWidget(self.stack)
        self._build_list(); self._build_lesson(); self._build_quiz()
        self.stack.setCurrentIndex(0)

    def _build_list(self):
        self.list_w = QWidget()
        self.list_lay = QVBoxLayout(self.list_w)
        self.list_lay.setContentsMargins(20,16,20,16)
        self.list_lay.setSpacing(14)
        self.stack.insertWidget(0, self.list_w)
        self._populate_list()

    def _populate_list(self):
        t = QLabel("📖  Grammaire & Conjugaison"); t.setObjectName("title")
        self.list_lay.addWidget(t); self.list_lay.addWidget(h_sep())

        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        container = QWidget(); container.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(container); lay.setSpacing(14)

        progress = db.get_grammar_progress()
        for cat, lessons in gd.get_lessons_by_category().items():
            cl = QLabel(f"── {cat} ──")
            cl.setStyleSheet(f"color:{ACCENT2}; font-size:15px; font-weight:bold;")
            lay.addWidget(cl)
            for l in lessons:
                card = card_frame()
                card.setCursor(Qt.CursorShape.PointingHandCursor)
                ch = QHBoxLayout(card); ch.setContentsMargins(16,12,16,12)
                done = progress.get(l["id"], {}).get("completed", 0)
                sc   = progress.get(l["id"], {}).get("score", 0)
                status = "✅" if done else "📘"
                extra = f"  ({sc}%)" if done else ""
                name = QLabel(f"{status}  {l['title']}{extra}")
                name.setStyleSheet("font-size:15px; font-weight:bold;")
                ch.addWidget(name); ch.addStretch()
                btn = QPushButton("Étudier  →")
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.setStyleSheet(f"background:{ACCENT2}33; color:{ACCENT2}; font-weight:bold; border-radius:6px; padding:6px 16px; font-size:13px;")
                btn.clicked.connect(lambda _, lid=l["id"]: self._open_lesson(lid))
                ch.addWidget(btn)
                lay.addWidget(card)
        lay.addStretch()
        scroll.setWidget(container)
        self.list_lay.addWidget(scroll)

    def _build_lesson(self):
        w = QWidget(); root = QVBoxLayout(w)
        root.setContentsMargins(20,16,20,16); root.setSpacing(14)
        top = QHBoxLayout()
        back = QPushButton("←  Retour")
        back.setCursor(Qt.CursorShape.PointingHandCursor)
        back.setStyleSheet(f"""
            QPushButton {{ background: transparent; color: {TEXT_DIM}; border: 2px solid #2a2a4a; border-radius: 8px; font-weight: bold; padding: 8px 16px; font-size: 14px; }}
            QPushButton:hover {{ background: #2a2a4a; color: {TEXT}; border-color: {TEXT_DIM}; }}
        """)
        back.clicked.connect(lambda: (self.refresh(), self.stack.setCurrentIndex(0)))
        top.addWidget(back)
        self.lesson_title = QLabel(""); self.lesson_title.setObjectName("title")
        top.addWidget(self.lesson_title); top.addStretch()
        root.addLayout(top); root.addWidget(h_sep())
        
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        
        center_w = QWidget(); center_lay = QHBoxLayout(center_w)
        
        from PyQt6.QtWidgets import QTextBrowser
        self.lesson_content = QTextBrowser()
        self.lesson_content.setOpenExternalLinks(True)
        # On met juste une police de base plus grande et on laisse Markdown faire le reste !
        self.lesson_content.setStyleSheet(f"background:transparent; border:none; font-family:'Segoe UI',Arial; font-size:16px; color:{TEXT};")
        self.lesson_content.setMaximumWidth(1000)
        
        center_lay.addStretch()
        center_lay.addWidget(self.lesson_content, 8)
        center_lay.addStretch()
        
        scroll.setWidget(center_w); root.addWidget(scroll)
        
        self.quiz_btn = accent_btn("🎯  Lancer le Quiz", ACCENT2)
        self.quiz_btn.setFixedHeight(48)
        self.quiz_btn.clicked.connect(self._start_quiz)
        root.addWidget(self.quiz_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        self.stack.addWidget(w)

    def _build_quiz(self):
        w = QWidget(); root = QVBoxLayout(w)
        root.setSpacing(12); root.setContentsMargins(20,14,20,14)
        top = QHBoxLayout()
        back = QPushButton("←  Retour à la leçon")
        back.setCursor(Qt.CursorShape.PointingHandCursor)
        back.setStyleSheet(f"""
            QPushButton {{ background: transparent; color: {TEXT_DIM}; border: 2px solid #2a2a4a; border-radius: 8px; font-weight: bold; padding: 8px 16px; font-size: 14px; }}
            QPushButton:hover {{ background: #2a2a4a; color: {TEXT}; border-color: {TEXT_DIM}; }}
        """)
        back.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        top.addWidget(back)
        self.g_progress = QProgressBar(); self.g_progress.setFixedHeight(18)
        top.addWidget(self.g_progress)
        self.g_score = QLabel("✓ 0  ✗ 0")
        self.g_score.setStyleSheet("font-size:15px; font-weight:bold;"); self.g_score.setFixedWidth(120)
        top.addWidget(self.g_score)
        root.addLayout(top)

        self.g_card = card_frame(); self.g_card.setMinimumHeight(120)
        gcl = QVBoxLayout(self.g_card); gcl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.g_q = QLabel(""); self.g_q.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.g_q.setStyleSheet("font-size:22px; font-weight:bold; color:#fff;")
        self.g_q.setWordWrap(True); 
        self.g_q_romaji = QLabel("")
        self.g_q_romaji.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.g_q_romaji.setStyleSheet(f"font-size:16px; color:{TEXT_DIM}; font-style:italic;")
        self.g_q_romaji.setWordWrap(True); gcl.addWidget(self.g_q_romaji)
        gcl.addWidget(self.g_q)
        root.addWidget(self.g_card)

        self.g_ans_w = QWidget(); gag = QGridLayout(self.g_ans_w); gag.setSpacing(10)
        self.g_btns = []
        for i in range(4):
            b = QPushButton(); b.setMinimumHeight(58); b.setStyleSheet(BTN_ANS)
            b.clicked.connect(lambda _, idx=i: self._g_answer(idx))
            gag.addWidget(b, i//2, i%2); self.g_btns.append(b)
        root.addWidget(self.g_ans_w)

        self.g_fb = QLabel(""); self.g_fb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.g_fb.setFixedHeight(30); root.addWidget(self.g_fb)

        self.g_next = QPushButton("Suivant  →")
        self.g_next.setStyleSheet(f"background:{BG4}; font-size:15px; font-weight:bold; padding:10px 40px; border-radius:9px;")
        sp = self.g_next.sizePolicy(); sp.setRetainSizeWhenHidden(True); self.g_next.setSizePolicy(sp)
        self.g_next.setVisible(False); self.g_next.clicked.connect(self._g_next_q)
        root.addWidget(self.g_next, alignment=Qt.AlignmentFlag.AlignCenter)
        root.addStretch()
        self.stack.addWidget(w)
        self._g_lesson = None; self._g_quiz = []; self._g_idx = 0; self._g_correct = 0; self._g_cidx = -1

    def _open_lesson(self, lid):
        l = gd.get_lesson(lid)
        if not l: return
        self._g_lesson = l
        self.lesson_title.setText(l["title"])
        self.lesson_content.setHtml(l["content"])
        self.quiz_btn.setVisible(bool(l.get("quiz")))
        self.stack.setCurrentIndex(1)

    def _start_quiz(self):
        if not self._g_lesson or not self._g_lesson.get("quiz"): return
        self._g_quiz = list(self._g_lesson["quiz"]); random.shuffle(self._g_quiz)
        self._g_idx = 0; self._g_correct = 0; self._g_total = 0
        self.g_progress.setRange(0, len(self._g_quiz)); self.g_progress.setValue(0)
        self.g_score.setText("✓ 0  ✗ 0")
        self._g_show(); self.stack.setCurrentIndex(2)

    def _g_show(self):
        if self._g_idx >= len(self._g_quiz):
            pct = round(self._g_correct / len(self._g_quiz) * 100) if self._g_quiz else 0
            db.set_grammar_progress(self._g_lesson["id"], 1 if pct >= 60 else 0, pct)
            GakuDialog.info(self, "Quiz Grammaire terminé",
                f"Score : {self._g_correct}/{len(self._g_quiz)} ({pct}%)")
            self.stack.setCurrentIndex(1); return
        q = self._g_quiz[self._g_idx]
        self.g_q.setText(q["q"])
        if "romaji" in q:
            self.g_q_romaji.setText(q["romaji"])
            self.g_q_romaji.setVisible(True)
        else:
            self.g_q_romaji.setVisible(False)
        choices = list(q["choices"]); random.shuffle(choices)
        self._g_cidx = choices.index(q["a"])
        for btn, c in zip(self.g_btns, choices):
            btn.setText(c); btn.setEnabled(True); btn.setStyleSheet(BTN_ANS)
        self.g_fb.setText(""); self.g_next.setVisible(False)
        self.g_progress.setValue(self._g_idx)

    def _g_answer(self, idx):
        ok = (idx == self._g_cidx)
        self._g_total += 1
        if ok: self._g_correct += 1
        for i, btn in enumerate(self.g_btns):
            btn.setEnabled(False)
            if i == self._g_cidx: btn.setStyleSheet(BTN_ANS_OK)
            elif i == idx and not ok: btn.setStyleSheet(BTN_ANS_FAIL)
        self.g_fb.setText("✅  Correct !" if ok else f"❌  Réponse : {self._g_quiz[self._g_idx]['a']}")
        self.g_fb.setStyleSheet(f"font-size:13px; color:{GREEN if ok else RED};")
        self.g_score.setText(f"✓ {self._g_correct}  ✗ {self._g_total - self._g_correct}")
        self.g_next.setVisible(True)
        if sfx_enabled(): play_sfx("correct" if ok else "wrong", sfx_vol())

    def _g_next_q(self):
        self._g_idx += 1; self._g_show()

    def _refresh_list(self):
        """Rebuild le premier onglet avec la progression mise à jour."""
        old = self.stack.widget(0)
        w = QWidget(); root = QVBoxLayout(w)
        root.setContentsMargins(20,16,20,16); root.setSpacing(14)
        t = QLabel("📖  Grammaire & Conjugaison"); t.setObjectName("title")
        root.addWidget(t); root.addWidget(h_sep())
        self._populate_list(root)
        root.addStretch()
        self.stack.insertWidget(0, w)
        self.stack.removeWidget(old); old.deleteLater()
        self.stack.setCurrentIndex(0)

    def refresh(self):
        old_w = self.stack.widget(0)
        if old_w:
            self.stack.removeWidget(old_w)
            old_w.deleteLater()
        
        self._build_list()
        self.stack.setCurrentIndex(0)


# ══════════════════════════════════════════════════════════════════════════════
# STATISTIQUES (V2 intégral — Heatmap, BarChart, SessionDetail, Historique)
# ══════════════════════════════════════════════════════════════════════════════

class ActivityHeatmap(QWidget):
    """Heatmap d'activité façon GitHub."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.activity = {}
        self.setMinimumHeight(160)
        self.setMouseTracking(True)

    def set_data(self, activity):
        self.activity = activity; self.update()

    def _cell_params(self):
        """Retourne les paramètres de grille (réutilisés dans paint et mouse)."""
        cell = 14; pad = 4; left_margin = 35; top_margin = 25
        cols = min(52, (self.width() - left_margin - 10) // (cell + pad))
        today = datetime.now().date()
        start = today - timedelta(days=today.weekday() + (cols - 1) * 7)
        return cell, pad, left_margin, top_margin, cols, today, start

    def mouseMoveEvent(self, event):
        cell, pad, left_margin, top_margin, cols, today, start = self._cell_params()
        mx, my = event.position().x(), event.position().y()
        rows = 7
        for c in range(cols):
            for r in range(rows):
                x = left_margin + c * (cell + pad)
                y = top_margin + r * (cell + pad)
                if x <= mx <= x + cell and y <= my <= y + cell:
                    date = start + timedelta(days=c * 7 + r)
                    if date > today:
                        QToolTip.hideText()
                        return
                    val = self.activity.get(date.strftime("%Y-%m-%d"), 0)
                    date_str = date.strftime("%d/%m/%y")
                    tip = f"{date_str}  —  {val} mot révisé{'s' if val > 1 else ''}" if val else f"{date_str}  —  Aucune activité"
                    QToolTip.showText(event.globalPosition().toPoint(), tip, self)
                    return
        QToolTip.hideText()

    def leaveEvent(self, event):
        QToolTip.hideText()

    def paintEvent(self, event):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        cell, pad, left_margin, top_margin, cols, today, start = self._cell_params()
        rows = 7
        max_v = max(self.activity.values(), default=1)
        p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        days_abbr = {0:"Lun",1:"Mar",2:"Mer",3:"Jeu",4:"Ven",5:"Sam",6:"Dim"}
        p.setPen(QPen(QColor(TEXT_DIM)))
        for r, text in days_abbr.items():
            y = top_margin + r*(cell+pad) + cell - 2
            p.drawText(QRect(0, y-12, left_margin-8, 14), Qt.AlignmentFlag.AlignRight, text)
        last_month = -1
        mois_noms = ["","Jan","Fév","Mar","Avr","Mai","Juin","Juil","Aoû","Sep","Oct","Nov","Déc"]
        for c in range(cols):
            for r in range(rows):
                date = start + timedelta(days=c*7+r)
                if date > today: continue
                val = self.activity.get(date.strftime("%Y-%m-%d"), 0)
                x = left_margin + c*(cell+pad); y = top_margin + r*(cell+pad)
                if r == 0 and date.month != last_month:
                    p.setPen(QPen(QColor(TEXT_DIM)))
                    p.drawText(QRect(x, 0, 40, 20), Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignBottom, mois_noms[date.month])
                    last_month = date.month
                if val == 0:
                    p.setBrush(QBrush(QColor("#1e1e3a"))); p.setPen(Qt.PenStyle.NoPen)
                else:
                    intensity = min(val/max(max_v,1), 1.0)
                    r_col = int(22 + intensity*(57-22)); g_col = int(40 + intensity*(211-40)); b_col = int(34 + intensity*(83-34))
                    p.setBrush(QBrush(QColor(r_col, g_col, b_col))); p.setPen(Qt.PenStyle.NoPen)
                p.drawRoundedRect(x, y, cell, cell, 3, 3)
                if date == today:
                    p.setPen(QPen(QColor(ACCENT), 1.5)); p.setBrush(Qt.BrushStyle.NoBrush)
                    p.drawRoundedRect(x, y, cell, cell, 3, 3)
        p.end()


class BarChart(QWidget):
    def __init__(self, data, colors, parent=None):
        super().__init__(parent)
        self.data = data
        self.colors = colors
        self.setMinimumHeight(220) 

    def paintEvent(self, e):
        if not self.data: return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        pad_b = 40
        pad_t = 30 
        pad_x = 20 
        max_v = max(v for _,v in self.data) or 1
        bar_w = (w - 2 * pad_x) / len(self.data) - 8
        for i, (label, val) in enumerate(self.data):
            x = pad_x + i * ((w - 2 * pad_x) / len(self.data)) + 4
            bar_h = (val / max_v) * (h - pad_b - pad_t)
            y = h - pad_b - bar_h
            
            col = QColor(self.colors[i % len(self.colors)])
            p.setBrush(QBrush(col))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(int(x), int(y), int(bar_w), int(bar_h), 6, 6)
            
            p.setPen(QPen(QColor("#ffffff"))) 
            p.setFont(QFont("Arial", 14, QFont.Weight.Bold))
            # Le "y - 25" permet de remonter le texte pour qu'il soit au-dessus de la colonne
            p.drawText(int(x), int(y) - 25, int(bar_w), 20, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom, str(val))
            
            # 3. Dessin du LABEL (Nom du deck / famille, en bas)
            p.setPen(QPen(QColor("#cccccc"))) # Texte gris clair
            p.setFont(QFont("Arial", 12, QFont.Weight.Bold)) # Police agrandie à 12pt gras
            # Je passe la limite d'affichage à 15 caractères (au lieu de 10) pour les longs noms de decks
            p.drawText(int(x), h - pad_b + 8, int(bar_w), pad_b, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, str(label)[:15])
            
        p.end()

class SessionDetailDialog(QDialog):
    """Détail d'une session — mots réussis/ratés avec actions rapides (V2 intégral)."""
    def __init__(self, session_id, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Détail de la session")
        self.setMinimumSize(700, 480); self.setModal(True)
        self.setStyleSheet(f"QDialog {{ background:{BG}; }}")
        lay = QVBoxLayout(self); lay.setSpacing(10); lay.setContentsMargins(16,16,16,16)

        details = db.get_session_details(session_id)
        ok_list  = [d for d in details if d["correct"]]
        ko_list  = [d for d in details if not d["correct"]]

        tab = QTabWidget()
        for label, items, color, is_success in [
            (f"✅ Réussis ({len(ok_list)})",  ok_list, GREEN, True),
            (f"❌ Ratés ({len(ko_list)})",    ko_list, RED,   False),
        ]:
            tbl = QTableWidget(len(items), 5)
            tbl.setHorizontalHeaderLabels(["Kana","Kanji","Traduction","Famille","Action rapide"])
            tbl.verticalHeader().setVisible(False)
            hh = tbl.horizontalHeader()
            hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
            hh.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
            hh.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
            tbl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            tbl.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
            for r, d in enumerate(items):
                tbl.setRowHeight(r, 42)
                for c, key in enumerate(["kana","kanji","traduction","famille"]):
                    tbl.setItem(r, c, QTableWidgetItem(str(d.get(key, ""))))
                wid = d.get("word_id")
                btn = QPushButton()
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                if is_success:
                    btn.setText("🎓 Maîtriser")
                    btn.setStyleSheet(f"background:#113320; color:{GREEN}; font-weight:bold; border:1px solid {GREEN}; border-radius:6px; padding:4px 10px;")
                    btn.clicked.connect(lambda *a, w_id=wid, b=btn: self._set_mastered(w_id, b))
                else:
                    btn.setText("⭐ À Focus")
                    btn.setStyleSheet(f"background:#332a0d; color:{GOLD}; font-weight:bold; border:1px solid {GOLD}; border-radius:6px; padding:4px 10px;")
                    btn.clicked.connect(lambda *a, w_id=wid, b=btn: self._set_focus(w_id, b))
                cell_w = QWidget(); cell_l = QHBoxLayout(cell_w)
                cell_l.setContentsMargins(4,2,4,2); cell_l.addWidget(btn)
                tbl.setCellWidget(r, 4, cell_w)
            tab.addTab(tbl, label)
        lay.addWidget(tab)
        close_btn = accent_btn("Fermer")
        close_btn.clicked.connect(self.accept)
        lay.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def _set_mastered(self, wid, btn):
        if wid:
            db.set_word_level(wid, 5)
            btn.setText("✓ Fait"); btn.setEnabled(False)
            btn.setStyleSheet(f"background:#2a2a4a; color:{TEXT_DIM}; border-radius:6px; padding:4px 10px;")

    def _set_focus(self, wid, btn):
        if wid:
            db.toggle_focus(wid)
            btn.setText("✓ Focus actif"); btn.setEnabled(False)
            btn.setStyleSheet(f"background:#2a2a4a; color:{TEXT_DIM}; border-radius:6px; padding:4px 10px;")


class StatsWidget(QWidget):
    request_quiz_action = pyqtSignal(dict, dict)

    def __init__(self, parent=None):
        super().__init__(parent); self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16,16,16,16); root.setSpacing(10)
        t = QLabel("📊  Statistiques"); t.setObjectName("title"); root.addWidget(t)
        root.addWidget(h_sep())
        self.tabs = QTabWidget(); root.addWidget(self.tabs)
        self.tab_overview = QWidget(); self.lay_overview = QVBoxLayout(self.tab_overview)
        self.lay_overview.setSpacing(20); self.lay_overview.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.tab_charts = QWidget(); self.lay_charts = QVBoxLayout(self.tab_charts)
        self.lay_charts.setSpacing(20); self.lay_charts.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.tab_history = QWidget(); self.lay_history = QVBoxLayout(self.tab_history)
        self.lay_history.setSpacing(10)
        self.tabs.addTab(self.tab_overview, "  👁️ Vue d'ensemble  ")
        self.tabs.addTab(self.tab_charts,   "  📈 Graphiques  ")
        self.tabs.addTab(self.tab_history,  "  🕒 Historique  ")
        self.refresh()

    def refresh(self):
        for lay in [self.lay_overview, self.lay_charts, self.lay_history]:
            while lay.count():
                item = lay.takeAt(0)
                if item.widget(): item.widget().deleteLater()

        stats = db.get_stats()
        self._cached_global_stats = stats # On garde ça en mémoire pour l'onglet Graphiques
        
        total = stats["total"]; due = stats["due_today"]
        by_deck = stats.get("by_deck", [])
        sess = stats["sessions"]; focus_c = stats["focus_count"]

        # ═════ ONGLET 1 : VUE D'ENSEMBLE ═════
        mastered = sum(c for l,c in stats["by_level"] if l==5)
        new_w    = sum(c for l,c in stats["by_level"] if l==0)
        streak = db.get_current_streak()
        kpi_row  = QHBoxLayout()
        for val, label, color in [
            (total,    "Total",      ACCENT),
            (due,      "À réviser", ORANGE),
            (mastered, "Maîtrisés", GREEN),
            (focus_c,  "⭐ Focus",  GOLD),
            (new_w,    "Nouveaux",  ACCENT2),
            (f"🔥 {streak}", "Jours d'affilée", "#ff9800"),
        ]:
            c = card_frame(); cl = QVBoxLayout(c); cl.setSpacing(2)
            v_l = QLabel(str(val)); v_l.setStyleSheet(f"font-size:32px; font-weight:bold; color:{color};")
            v_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            n_l = QLabel(label); n_l.setStyleSheet(f"font-size:12px; color:{TEXT_DIM};")
            n_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(v_l); cl.addWidget(n_l); kpi_row.addWidget(c)
        kw = QWidget(); kw.setLayout(kpi_row); self.lay_overview.addWidget(kw)

        pct = round(mastered/total*100) if total else 0
        pl  = QLabel(f"Progression globale  —  {mastered}/{total}  ({pct}%)")
        pl.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;"); self.lay_overview.addWidget(pl)
        prog = QProgressBar(); prog.setRange(0,total or 1); prog.setValue(mastered)
        prog.setFormat(f"  {pct}%"); prog.setFixedHeight(22); self.lay_overview.addWidget(prog)

        hl = QLabel("🟩 Frise d'activité")
        hl.setStyleSheet("font-size:15px; font-weight:bold;"); self.lay_overview.addWidget(hl)
        hm = ActivityHeatmap()
        hm.set_data(db.get_activity_log(365)) 
        self.lay_overview.addWidget(hm)
        
        # --- Graphique des Decks déplacé dans l'onglet 1 ---
        if by_deck and len(by_deck) > 1:
            dl = QLabel("Répartition des cartes par Deck")
            dl.setStyleSheet("font-size:18px; font-weight:bold; margin-top: 15px;")
            self.lay_overview.addWidget(dl)
            self.lay_overview.addWidget(BarChart([(d,c) for d,c in by_deck], [ACCENT2, GREEN, ORANGE, GOLD, ACCENT, "#9c27b0", "#ff5722"]))
            
        self.lay_overview.addStretch()

        # ═════ ONGLET 2 : GRAPHIQUES ═════
        header_charts = QHBoxLayout()
        cl_lbl = QLabel("📊 Statistiques Détaillées")
        cl_lbl.setStyleSheet("font-size:16px; font-weight:bold;")
        header_charts.addWidget(cl_lbl)
        header_charts.addStretch()
        
        # Le sélecteur de Deck
        self.chart_deck_cb = QComboBox()
        self.chart_deck_cb.setMinimumWidth(250)
        self.chart_deck_cb.addItem("🌍 Total du Profil", None) # Option globale
        for did, dname in stats.get("decks_info", []):
            self.chart_deck_cb.addItem(f"📁 {dname}", did)
            
        # Restaurer la sélection si elle existait avant le refresh
        if hasattr(self, '_last_chart_deck_id'):
            idx = self.chart_deck_cb.findData(self._last_chart_deck_id)
            if idx >= 0: self.chart_deck_cb.setCurrentIndex(idx)
            
        self.chart_deck_cb.currentIndexChanged.connect(self._render_charts)
        header_charts.addWidget(self.chart_deck_cb)
        
        hw = QWidget(); hw.setLayout(header_charts)
        self.lay_charts.addWidget(hw)
        
        # Conteneur qui sera mis à jour par la fonction _render_charts
        self.charts_container = QWidget()
        self.charts_layout = QVBoxLayout(self.charts_container)
        self.charts_layout.setContentsMargins(0,10,0,0)
        self.lay_charts.addWidget(self.charts_container)
        self.lay_charts.addStretch()
        
        # Lancement de l'affichage initial
        self._render_charts()

        # ═════ ONGLET 3 : HISTORIQUE ═════
        # --- (Colle ici ton code actuel pour l'historique de l'onglet 3) ---
        # (le header_row avec le bouton reset, la boucle for r,s in enumerate(sess): ...)
        header_row = QHBoxLayout()
        sl = QLabel("Sessions récentes (Double-cliquez pour voir le détail)")
        sl.setStyleSheet("font-size:15px; font-weight:bold;")
        header_row.addWidget(sl)
        header_row.addStretch()

        btn_reset = QPushButton("🗑️ Tout effacer")
        btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_reset.setStyleSheet(f"background:{RED}33; color:{RED}; font-weight:bold; border:1px solid {RED}; border-radius:6px; padding:6px 12px;")
        btn_reset.clicked.connect(self._clear_all_history)
        header_row.addWidget(btn_reset)
        hw_hist = QWidget(); hw_hist.setLayout(header_row)
        self.lay_history.addWidget(hw_hist)

        if sess:
            tbl = QTableWidget(len(sess), 6)
            tbl.setHorizontalHeaderLabels(["Date","Mode","Filtre","Questions","Score", "Action"])
            tbl.verticalHeader().setVisible(False)
            tbl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            tbl.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
            tbl.setAlternatingRowColors(True)
            
            hh = tbl.horizontalHeader()
            hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
            hh.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
            hh.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
            hh.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)

            for r,s in enumerate(sess):
                tbl.setRowHeight(r, 44)
                date_s = s.get("date_debut","")[:16]
                total_q= s.get("total_questions",0); total_c=s.get("total_correct",0)
                pct_s  = f"{round(total_c/total_q*100)}%" if total_q else "—"
                status = s.get("status", "finished")
                status_lbl = "⏸️ En pause" if status == "paused" else "✅ Terminé"
                
                for c,v in enumerate([date_s, status_lbl, s.get("filtre",""), str(total_q), f"{total_c}/{total_q} ({pct_s})"]):
                    tbl.setItem(r,c,QTableWidgetItem(v))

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
                
                del_btn = QPushButton("✕")
                del_btn.setFixedSize(30, 30)
                del_btn.setToolTip("Supprimer cette session")
                del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                del_btn.setStyleSheet(f"background:#3a0d0d; color:{RED}; font-size:14px; font-weight:bold; border-radius:6px; padding:0;")
                del_btn.clicked.connect(lambda *args, s_id=sid: self._delete_session(s_id))
                al.addWidget(del_btn)
                tbl.setCellWidget(r, 5, aw)

            def _show_detail(row, col, sess=sess):
                if col == 5: return
                sid = sess[row].get("id")
                if sid:
                    from PyQt6.QtWidgets import QDialog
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
        if GakuDialog.ask(self, "Supprimer", "Supprimer cette session de l'historique ?"):
            db.delete_session(session_id); self.refresh()

    def _clear_all_history(self):
        if GakuDialog.ask(self, "Tout effacer",
                "Supprimer TOUT l'historique des sessions ?\nCette action est irréversible."):
            db.clear_all_sessions(); self.refresh()

    def _resume_session(self, sess):
        cfg_str   = sess.get("config") or "{}"
        state_str = sess.get("state") or "{}"
        try:
            cfg = json.loads(cfg_str); state = json.loads(state_str)
            if not cfg or not state: raise ValueError
        except Exception:
            GakuDialog.warn(self, "Erreur", "Données de session corrompues ou manquantes."); return
        self.request_quiz_action.emit(cfg, state)

    def _retry_session(self, sess):
        cfg_str = sess.get("config") or "{}"
        try:
            cfg = json.loads(cfg_str)
            if not cfg: raise ValueError
        except Exception:
            GakuDialog.warn(self, "Erreur", "Configuration introuvable.\n(Ancienne session V1 ?)"); return
        self.request_quiz_action.emit(cfg, {})

    def _render_charts(self, *args):
        """Met à jour les graphiques de l'onglet 2 quand on change de deck dans la combobox"""
        # On vide le conteneur des graphiques
        while self.charts_layout.count():
            item = self.charts_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()
            
        deck_id = self.chart_deck_cb.currentData()
        self._last_chart_deck_id = deck_id # Mémorise le choix
        
        # Récupération des données (Globales ou Deck spécifique)
        if deck_id is None:
            by_lvl = self._cached_global_stats["by_level"]
            by_fam = self._cached_global_stats["by_famille"]
        else:
            d_stats = db.get_deck_charts(deck_id)
            by_lvl = d_stats["by_level"]
            by_fam = d_stats["by_famille"]
            
        # Graphique 1 : Distribution SRS
        ll = QLabel(f"Distribution par niveau SRS {'(Tous les Decks)' if deck_id is None else ''}")
        ll.setStyleSheet("font-size:15px; font-weight:bold;")
        self.charts_layout.addWidget(ll)
        lvl_d = {l:0 for l in range(6)}
        for l,c in by_lvl: lvl_d[l] = c
        self.charts_layout.addWidget(BarChart(
            [(db.LEVEL_NAMES[l], lvl_d[l]) for l in range(6)], LEVEL_COLORS
        ))
        
        # Graphique 2 : Top Familles
        if by_fam:
            fl = QLabel(f"Top familles {'(Tous les Decks)' if deck_id is None else ''}")
            fl.setStyleSheet("font-size:15px; font-weight:bold; margin-top: 20px;")
            self.charts_layout.addWidget(fl)
            self.charts_layout.addWidget(BarChart(
                [(f,c) for f,c in by_fam],
                [ACCENT,ORANGE,GOLD,GREEN,ACCENT2,"#9c27b0","#ff5722","#795548","#607d8b",ACCENT]
            ))
        else:
            empty = QLabel("Pas assez de données pour les familles.")
            empty.setStyleSheet(f"color:{TEXT_DIM}; font-style:italic;")
            self.charts_layout.addWidget(empty)

class LibraryStoreDialog(QDialog):
    """Fenêtre listant tous les decks pré-installés (Design Moderne 3 colonnes)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Bibliothèque Gaku")
        # On agrandit un peu la fenêtre pour bien faire tenir les 3 colonnes
        self.setMinimumSize(1020, 700) 
        self.setModal(True)
        self.setStyleSheet(f"QDialog {{ background:{BG}; }}")
        self.installed_count = 0
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0,0,0,0)
        lay.setSpacing(0)

        # ── HEADER ──
        header = QWidget()
        header.setStyleSheet(f"background:{BG2}; border-bottom:1px solid #252540;")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(30,20,30,20)
        t = QLabel("📚  Bibliothèque Gaku")
        t.setStyleSheet(f"font-size:22px; font-weight:bold; color:{ACCENT2};")
        hl.addWidget(t)
        hl.addStretch()
        close_btn = QPushButton("✕")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet(f"font-size:22px; font-weight:bold; color:{TEXT_DIM}; background:transparent;")
        close_btn.clicked.connect(self.accept)
        hl.addWidget(close_btn)
        lay.addWidget(header)

        # ── SCROLL AREA ──
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border:none; background:transparent; }")
        
        container = QWidget()
        container.setStyleSheet("background:transparent;")
        
        # On utilise un QGridLayout classique pour forcer exactement 3 colonnes
        grid = QGridLayout(container)
        grid.setSpacing(25) # Espacement entre les cartes
        grid.setContentsMargins(30, 30, 30, 30)
        grid.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        current_decks = [d["name"] for d in db.get_decks()]

        # Dictionnaire pour associer chaque thème à un emoji et une couleur
        visuals = {
            "JLPT N5 - Vocabulaire essentiel": ("📝", "#4ea8de"), # Bleu clair
            "Salutations & Expressions":       ("💬", "#ff8fa3"), # Rose
            "Nombres, Heures & Compteurs":     ("🔢", "#ffd166"), # Jaune
            "Jours, Mois & Calendrier":        ("📅", "#06d6a0"), # Vert menthe
            "Vêtements & Accessories":         ("👕", "#b5179e"), # Violet
            "Nourriture & Boissons":           ("🍱", "#2dc653"), # Vert
            "Maison & Vie quotidienne":        ("🏠", "#4ea8de"),
            "Ville, Transports & Directions":  ("🚉", "#ffd166"),
            "École & Études":                  ("🎒", "#ff8fa3"),
            "Corps & Santé":                   ("🏥", "#06d6a0"),
            "Travail & Société":               ("🏢", "#b5179e"),
            "Nature, Météo & Animaux":         ("🌳", "#2dc653"),
            "Couleurs & Formes":               ("🎨", "#b5179e"),
            "Émotions & Sentiments":           ("💖", "#ff8fa3"),
            "Technologie & Communication":     ("📱", "#06d6a0"),
            "Loisirs & Sports":                ("⚽","#4ea8de" ),
            "Achats & Argent":                 ("💴", "#ffd166"),
        }

        row, col = 0, 0

        for key, cards in db.LIBRARY_DECKS.items():
            icon_str, border_color = visuals.get(key, ("📚", ACCENT2))

            # ── LA CARTE ──
            card = QFrame()
            card.setObjectName("card_frame") # Nommer l'objet pour un ciblage précis
            card.setFixedSize(280, 230)
            
            card.setStyleSheet(f"""
                QFrame#card_frame {{
                    background-color: {BG3};
                    border-left: 8px solid {border_color};
                    
                    /* Coins asymétriques: Droits à gauche, arrondis à droite */
                    border-top-left-radius: 0px;
                    border-bottom-left-radius: 0px;
                    border-top-right-radius: 12px;
                    border-bottom-right-radius: 12px;
                }}
            """)
            cl = QVBoxLayout(card)
            cl.setContentsMargins(20, 24, 20, 20)
            cl.setSpacing(8)

            # Icône
            icon_lbl = QLabel(icon_str)
            icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon_lbl.setStyleSheet("font-size: 42px; background: transparent;")
            cl.addWidget(icon_lbl)

            # Titre
            title = QLabel(key)
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            title.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff; background: transparent;")
            title.setWordWrap(True)
            cl.addWidget(title)

            # Sous-titre (Nombre de cartes)
            count = QLabel(f"{len(cards)} cartes")
            count.setAlignment(Qt.AlignmentFlag.AlignCenter)
            count.setStyleSheet(f"font-size: 13px; color: {TEXT_DIM}; background: transparent;")
            cl.addWidget(count)

            cl.addStretch()

            # Bouton
            is_installed = key in current_decks
            btn = QPushButton("✅  Installé" if is_installed else "＋  Ajouter")
            btn.setFixedHeight(36)
            
            if is_installed:
                btn.setEnabled(False)
                btn.setStyleSheet(f"background:#113320; color:{GREEN}; border-radius:8px; font-weight:bold; font-size:13px; border:none;")
            else:
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.setStyleSheet(f"""
                    QPushButton {{ background:#252540; color:#ffffff; border-radius:8px; font-weight:bold; font-size:13px; border:none; }}
                    QPushButton:hover {{ background:{border_color}; color:#ffffff; }}
                """)
                btn.clicked.connect(lambda _, k=key, b=btn: self._install(k, b))
                
            cl.addWidget(btn)
            
            grid.addWidget(card, row, col)
            col += 1
            if col > 2:
                col = 0
                row += 1

        scroll.setWidget(container)
        lay.addWidget(scroll)

    def _install(self, key, btn):
        did, n = db.install_library_deck(key)
        if did and did != -1:
            btn.setText("✅  Installé")
            btn.setEnabled(False)
            btn.setStyleSheet(f"background:#113320; color:{GREEN}; border-radius:8px; font-weight:bold; font-size:13px; border:none;")
            self.installed_count += 1
            GakuDialog.info(self, "Succès", f"Le deck « {key} » a été ajouté à votre collection !")

# ══════════════════════════════════════════════════════════════════════════════
# IMPORTATION (V3 — avec bibliothèque + import ciblé dans un deck)
# ══════════════════════════════════════════════════════════════════════════════

class ImportWidget(QWidget):
    imported = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent); self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30,20,30,20); root.setSpacing(18)
        root.setAlignment(Qt.AlignmentFlag.AlignTop)
        t = QLabel("📥  Importer des Cartes"); t.setObjectName("title")
        root.addWidget(t); root.addWidget(h_sep())

        # ── Bibliothèque pré-installée (MODIFIÉ POUR BOUTON) ──
        lib_box = QGroupBox("📚  Bibliothèque Gaku (Decks pré-installés)")
        ll = QVBoxLayout(lib_box); ll.setSpacing(14); ll.setContentsMargins(20,24,20,20)
        
        info_lib = QLabel("Explorez notre collection de decks thématiques créés spécialement pour l'apprentissage du japonais. (JLPT, Mots courants, Thèmes...)")
        info_lib.setStyleSheet(f"color:{TEXT_DIM}; font-size:14px;")
        info_lib.setWordWrap(True)
        ll.addWidget(info_lib)
        
        btn_open_lib = accent_btn("🔍  Ouvrir la Bibliothèque des Decks", ACCENT2)
        btn_open_lib.setFixedHeight(46)
        btn_open_lib.clicked.connect(self._open_library_store)
        ll.addWidget(btn_open_lib, alignment=Qt.AlignmentFlag.AlignLeft)
        
        root.addWidget(lib_box)
        root.addWidget(h_sep())

        # ── Import CSV / Excel (Garde le reste du code tel quel...) ──
        imp_box = QGroupBox("📄  Importer un fichier CSV / Excel")
        il = QVBoxLayout(imp_box); il.setSpacing(10)
        # ... (Tout ton ancien code CSV/Excel et JSON ici, ne le modifie pas) ...
        
        info = QLabel(
            "Importez un fichier CSV ou Excel (.xlsx).\n"
            "Colonnes reconnues : kana, kanji, romaji, traduction, famille, sens/exemple\n"
            "(noms flexibles : translation, francais, type, category…)"
        )
        info.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;")
        il.addWidget(info)

        # Deck cible
        deck_row = QHBoxLayout()
        deck_row.addWidget(QLabel("Deck cible :"))
        self.target_cb = QComboBox(); self.target_cb.setMinimumWidth(220)
        deck_row.addWidget(self.target_cb); deck_row.addStretch()
        btn_new_deck = accent_btn("＋  Nouveau deck")
        btn_new_deck.clicked.connect(self._new_target_deck)
        deck_row.addWidget(btn_new_deck)
        il.addLayout(deck_row)

        file_row = QHBoxLayout()
        self.path_lbl = QLineEdit()
        self.path_lbl.setPlaceholderText("Aucun fichier sélectionné…")
        self.path_lbl.setReadOnly(True)
        file_row.addWidget(self.path_lbl)
        btn_b = QPushButton("📁  Parcourir…")
        btn_b.clicked.connect(self._browse)
        file_row.addWidget(btn_b)
        il.addLayout(file_row)

        self.btn_import = accent_btn("⬆  Importer")
        self.btn_import.setEnabled(False)
        self.btn_import.clicked.connect(self._import)
        il.addWidget(self.btn_import, alignment=Qt.AlignmentFlag.AlignLeft)

        self.result_lbl = QLabel("")
        self.result_lbl.setWordWrap(True)
        self.result_lbl.setStyleSheet("font-size:13px;")
        il.addWidget(self.result_lbl)
        root.addWidget(imp_box)

        # ── Import JSON ──
        json_box = QGroupBox("📦  Importer un deck Gaku (.gaku.json)")
        jl = QVBoxLayout(json_box); jl.setSpacing(8)
        jl.addWidget(QLabel("Importez un deck exporté depuis Gaku pour le partage entre utilisateurs."))
        btn_json = accent_btn("📥  Importer un fichier .json", ACCENT2)
        btn_json.clicked.connect(self._import_json)
        jl.addWidget(btn_json, alignment=Qt.AlignmentFlag.AlignLeft)
        root.addWidget(json_box)
        root.addStretch()

    def _open_library_store(self):
        """Ouvre la fenêtre modale listant tous les decks."""
        dlg = LibraryStoreDialog(self)
        dlg.exec()
        if dlg.installed_count > 0:
            self.imported.emit()

    def refresh_decks(self):
        self.target_cb.clear()
        for d in db.get_decks():
            self.target_cb.addItem(d["name"], d["id"])

    def _install_lib(self, key):
        did, n = db.install_library_deck(key)
        if did == -1:
            QMessageBox.information(self, "Déjà installé", f"Le deck '{key}' est déjà présent dans vos decks !")
            return
        if did:
            GakuDialog.info(self, "Deck installé", f"📦 «{key}» installé avec {n} cartes.")
            self.imported.emit()
        else:
            GakuDialog.warn(self, "Erreur", "Deck introuvable.")

    def _new_target_deck(self):
        d = InputDialog("Nouveau Deck", "Nom du deck :", parent=self)
        if d.exec() == QDialog.DialogCode.Accepted:
            deck_name = d.value().strip()
            if deck_name:
                db.create_deck(deck_name)
                self.refresh_decks()
                for i in range(self.target_cb.count()):
                    if deck_name in self.target_cb.itemText(i):
                        self.target_cb.setCurrentIndex(i)
                        break

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Ouvrir", str(Path.home()),
            "Fichiers supportés (*.csv *.xlsx *.xls);;CSV (*.csv);;Excel (*.xlsx *.xls)"
        )
        if path:
            self.path_lbl.setText(path)
            self.btn_import.setEnabled(True)
            self.result_lbl.setText("")

    def _import(self):
        self.sender().setEnabled(False)
        QApplication.processEvents()
        try:
            path = self.path_lbl.text()
            did  = self.target_cb.currentData()
            if not path: return
            if not did:
                GakuDialog.warn(self, "Deck manquant", "Sélectionnez ou créez un deck cible d'abord."); return
            self.btn_import.setEnabled(False); self.btn_import.setText("Importation…")
            if path.lower().endswith((".xlsx",".xls")):
                added, skipped, errors = db.import_from_excel(path, did)
            else:
                added, skipped, errors = db.import_from_csv(path, did)
            self.btn_import.setEnabled(True); self.btn_import.setText("⬆  Importer")
            if errors:
                self.result_lbl.setText("❌ " + "\n".join(errors))
                self.result_lbl.setStyleSheet(f"color:{RED}; font-size:13px;")
            else:
                self.result_lbl.setText(f"✅  {added} ajouté(s)  •  {skipped} ignoré(s)")
                self.result_lbl.setStyleSheet(f"color:{GREEN}; font-size:13px;")
                if added > 0: self.imported.emit()
        finally:
            self.sender().setEnabled(True)

    def _import_json(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Ouvrir un deck Gaku", str(Path.home()),
            "Gaku Deck (*.gaku.json *.json)"
        )
        if not path: return
        try:
            did, n = db.import_deck_from_json(path)
            GakuDialog.info(self, "Deck importé", f"📦 Deck importé avec {n} cartes.")
            self.imported.emit()
        except Exception as e:
            GakuDialog.warn(self, "Erreur d'import", str(e))


# ══════════════════════════════════════════════════════════════════════════════
# PARAMÈTRES (V2 intégral + gestion profil + Paramètres IA V3)
# ══════════════════════════════════════════════════════════════════════════════

class SettingsWidget(QWidget):
    switch_profile_signal = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.s = QSettings("Gaku", "V3")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(40,30,40,30); root.setSpacing(18)
        root.setAlignment(Qt.AlignmentFlag.AlignTop)
        t = QLabel("⚙️  Paramètres"); t.setObjectName("title")
        root.addWidget(t); root.addWidget(h_sep())

        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.Shape.NoFrame)
        inner = QWidget(); il = QVBoxLayout(inner); il.setSpacing(20)
        scroll.setWidget(inner); root.addWidget(scroll)

        # ── Profil (V3) ──
        prof_box = QGroupBox("👤  Profil actif")
        pl = QFormLayout(prof_box); pl.setSpacing(12)
        p = db.get_active_profile()
        self.profile_lbl = QLabel(p["name"] if p else "—")
        self.profile_lbl.setStyleSheet("font-size:18px; font-weight:bold;")
        pl.addRow("Profil :", self.profile_lbl)
        self.remember_profile_chk = QCheckBox("Lancer automatiquement ce profil au démarrage")
        self.remember_profile_chk.setChecked(bool(self.s.value("remember_profile", False, type=bool)))
        pl.addRow(self.remember_profile_chk)
        btn_switch = QPushButton("🔄  Changer de profil")
        btn_switch.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_switch.setStyleSheet(f"padding:10px 20px; border-radius:8px;")
        btn_switch.clicked.connect(self.switch_profile_signal)
        pl.addRow(btn_switch)
        il.addWidget(prof_box)

        # ── Sons ──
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

        # ── TTS ──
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

        # ── Timer ──
        tmr_box = QGroupBox("⏱️  Timer")
        tm = QFormLayout(tmr_box); tm.setSpacing(12)
        self.timer_chk = QCheckBox("Activer le timer (compte à rebours)")
        self.timer_chk.setChecked(bool(self.s.value("timer_enabled", False, type=bool)))
        tm.addRow(self.timer_chk)
        self.timer_sp = QSpinBox()
        self.timer_sp.setRange(3,60)
        self.timer_sp.setValue(self.s.value("timer_seconds",10,type=int))
        self.timer_sp.setSuffix(" secondes")
        tm.addRow("Durée :", self.timer_sp)
        il.addWidget(tmr_box)

        # ── Mode inverse ──
        dir_box = QGroupBox("🔄  Mode Inverse (FR → JP)")
        dl = QFormLayout(dir_box)
        self.rev_cb = QComboBox()
        self.rev_cb.addItems(["Kana uniquement","Romaji uniquement","Kana + Romaji"])
        self.rev_cb.setCurrentIndex(self.s.value("reverse_display", 0, type=int))
        dl.addRow("Affichage des réponses :", self.rev_cb)
        il.addWidget(dir_box)

        # ── IA Phrases ──
        ai_box = QGroupBox("🤖  Générateur de Phrases (IA)")
        al = QFormLayout(ai_box); al.setSpacing(12)
        
        self.phrase_kana_chk = QCheckBox("Afficher les phrases 100% en Kana (Cacher les Kanji)")
        self.phrase_kana_chk.setChecked(bool(self.s.value("phrase_kana_only", True, type=bool)))
        al.addRow(self.phrase_kana_chk)
        
        al.addRow(QLabel("Clé API Gemini"))
        il.addWidget(ai_box)

        # ── Sauvegarde ──
        btn_save = accent_btn("💾  Sauvegarder", GREEN)
        btn_save.clicked.connect(self._save)
        il.addWidget(btn_save, alignment=Qt.AlignmentFlag.AlignLeft)
        self.save_lbl = QLabel("")
        self.save_lbl.setStyleSheet(f"color:{GREEN}; font-size:13px;")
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
        self.s.setValue("phrase_kana_only", self.phrase_kana_chk.isChecked())
        self.s.setValue("remember_profile", self.remember_profile_chk.isChecked())
        self.s.sync()
        self.save_lbl.setText("✅  Paramètres sauvegardés !")
        QTimer.singleShot(3000, lambda: self.save_lbl.setText(""))

    def has_unsaved_changes(self) -> bool:
        if self.sfx_chk.isChecked() != bool(self.s.value("sfx_enabled", True, type=bool)): return True
        if self.sfx_vol.value() != self.s.value("sfx_volume", 70, type=int): return True
        if self.auto_tts_chk.isChecked() != bool(self.s.value("auto_tts", False, type=bool)): return True
        if self.tts_vol.value() != self.s.value("tts_volume", 80, type=int): return True
        if self.timer_chk.isChecked() != bool(self.s.value("timer_enabled", False, type=bool)): return True
        if self.timer_sp.value() != self.s.value("timer_seconds", 10, type=int): return True
        if self.rev_cb.currentIndex() != self.s.value("reverse_display", 0, type=int): return True
        if self.remember_profile_chk.isChecked() != bool(self.s.value("remember_profile", False, type=bool)): return True
        if self.phrase_kana_chk.isChecked() != bool(self.s.value("phrase_kana_only", True, type=bool)): return True
        return False

    def refresh(self):
        self.sfx_chk.setChecked(bool(self.s.value("sfx_enabled", True, type=bool)))
        self.sfx_vol.setValue(self.s.value("sfx_volume", 70, type=int))
        self.auto_tts_chk.setChecked(bool(self.s.value("auto_tts", False, type=bool)))
        self.tts_vol.setValue(self.s.value("tts_volume", 80, type=int))
        self.timer_chk.setChecked(bool(self.s.value("timer_enabled", False, type=bool)))
        self.timer_sp.setValue(self.s.value("timer_seconds", 10, type=int))
        self.rev_cb.setCurrentIndex(self.s.value("reverse_display", 0, type=int))
        self.phrase_kana_chk.setChecked(bool(self.s.value("phrase_kana_only", True, type=bool)))
        self.remember_profile_chk.setChecked(bool(self.s.value("remember_profile", False, type=bool)))

# ══════════════════════════════════════════════════════════════════════════════
# FENÊTRE PRINCIPALE (V3 — 9 pages)
# ══════════════════════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gaku  —  V3")
        ico_path = Path(__file__).parent / "img assets" / "GakuLogo.ico"
        png_path = Path(__file__).parent / "img assets" / "GakuLogo.png"
        if ico_path.exists():
            self.setWindowIcon(QIcon(str(ico_path)))
        elif png_path.exists():
            self.setWindowIcon(QIcon(str(png_path)))
        self.setMinimumSize(1100, 700)
        self.resize(1200, 840)
        self._build()

    def _build(self):
        central = QWidget(); self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        self.sidebar = SideBar()
        self.sidebar.page_changed.connect(self._on_page)
        root.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background:transparent;")
        root.addWidget(self.stack)

        # Pages : 0=Quiz 1=Kana 2=Kanji 3=Decks 4=Numéros 5=Grammaire 6=Stats 7=Import 8=Settings
        self.quiz_w     = QuizWidget()
        self.kana_w     = KanaQuizWidget()
        self.kanji_w    = KanjiWidget()
        self.decks_w    = DecksWidget()
        self.course_w   = CourseWidget() # <-- LE NOUVEAU WIDGET
        self.stats_w    = StatsWidget()
        self.stats_w.request_quiz_action.connect(self._handle_quiz_action)
        self.import_w   = ImportWidget()
        self.settings_w = SettingsWidget()
        self.settings_w.switch_profile_signal.connect(self._switch_profile)

        for w in [self.quiz_w, self.kana_w, self.kanji_w, self.decks_w,
                  self.course_w,
                  self.stats_w, self.import_w, self.settings_w]:
            self.stack.addWidget(w)

        self.import_w.imported.connect(self._on_import)

        # Sélectionner Quiz par défaut
        self.sidebar.select(0)

    def _on_page(self, idx: int):
        current_idx = self.stack.currentIndex()
        current_widget = self.stack.currentWidget()
        
        if current_widget == getattr(self, "settings_w", None) and idx != current_idx:
            if hasattr(self.settings_w, "has_unsaved_changes") and self.settings_w.has_unsaved_changes():
                rep = QMessageBox.question(
                    self, "Modifications non enregistrées",
                    "Vous avez des modifications non enregistrées.\nVoulez-vous vraiment quitter sans sauvegarder ?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                if rep == QMessageBox.StandardButton.No:
                    self.sidebar.blockSignals(True)
                    self.sidebar.select(current_idx)
                    self.sidebar.blockSignals(False)
                    return
                else:
                    self.settings_w.refresh()

        self.stack.setCurrentIndex(idx)
        pages = [self.quiz_w, self.kana_w, self.kanji_w, self.decks_w,
                 self.course_w,
                 self.stats_w, self.import_w, self.settings_w]
        w = pages[idx]
        if w is self.quiz_w:    self.quiz_w.refresh()
        elif w is self.decks_w: self.decks_w.refresh()
        elif w is self.stats_w: self.stats_w.refresh()
        elif w is self.import_w: self.import_w.refresh_decks()
        elif w is self.course_w: self.course_w.refresh()

    def _handle_quiz_action(self, cfg: dict, state: dict):
        self.sidebar.select(0)
        self.quiz_w._start(cfg, state)

    def _on_import(self):
        self.quiz_w.refresh()
        self.decks_w.refresh()
        self.stats_w.refresh()

    def _switch_profile(self):
        dlg = ProfileSelector(self)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.selected_id:
            db.set_active_profile(dlg.selected_id)
            db.migrate_orphan_words(dlg.selected_id)
            QMessageBox.information(self, "Changement de profil", "Le profil a bien été chargé !")
            QTimer.singleShot(50, self._rebuild_ui)
    
    def _rebuild_ui(self):
        """Détruit toutes les pages actuelles et les recrée pour vider tous les caches."""
        
        # 1. Mise à jour du titre de la fenêtre
        p = db.get_active_profile()
        self.setWindowTitle(f"Gaku — V3 — {p['name'] if p else ''}")

        # 2. On vide entièrement le conteneur principal (supprime les anciens widgets)
        while self.stack.count():
            widget = self.stack.widget(0)
            self.stack.removeWidget(widget)
            widget.deleteLater()

        # 3. On recrée TOUTES les pages de zéro
        self.quiz_w     = QuizWidget()
        self.kana_w     = KanaQuizWidget()
        self.kanji_w    = KanjiWidget()
        self.decks_w    = DecksWidget()
        # Correction ici : Utilisation du widget CourseWidget unique
        self.course_w   = CourseWidget() 
        self.stats_w    = StatsWidget()
        self.stats_w.request_quiz_action.connect(self._handle_quiz_action)
        self.import_w   = ImportWidget()
        self.settings_w = SettingsWidget()
        self.settings_w.switch_profile_signal.connect(self._switch_profile)

        # On ajoute les widgets dans le bon ordre à la stack (0 à 7)
        for w in [self.quiz_w, self.kana_w, self.kanji_w, self.decks_w,
                  self.course_w, self.stats_w, self.import_w, self.settings_w]:
            self.stack.addWidget(w)

        self.import_w.imported.connect(self._on_import)

        # On force la sidebar à revenir sur le Quiz (index 0)
        self.sidebar.blockSignals(True)
        self.sidebar.select(0)
        self.sidebar.blockSignals(False)
        self.stack.setCurrentIndex(0)


# ══════════════════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE
# ══════════════════════════════════════════════════════════════════════════════

def main():
    db.init_db()

    # ── Forcer l'icône dans la barre des tâches (Windows) ──
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('gaku.japanese.flashcards.v3')
    except Exception:
        pass

    app = QApplication(sys.argv)
    logo_path = Path(__file__).parent / "img assets" / "GakuLogo.png"
    if logo_path.exists():
        app.setWindowIcon(QIcon(str(logo_path)))
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)

    # Initialiser pygame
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

    # ── Sélection du profil (MODIFIÉ) ──
    profiles = db.get_profiles()
    if not profiles:
        db.create_profile("Joueur 1")
        profiles = db.get_profiles()

    settings = QSettings("Gaku", "V3")
    remember_active = bool(settings.value("remember_profile", False, type=bool))
    last_profile_id = settings.value("active_profile_id", -1, type=int)

    selected_id = None

    if remember_active and last_profile_id != -1:
        if any(p["id"] == last_profile_id for p in profiles):
            selected_id = last_profile_id

    if selected_id is None:
        if len(profiles) == 1:
            selected_id = profiles[0]["id"]
        else:
            dlg = ProfileSelector()
            if dlg.exec() != QDialog.DialogCode.Accepted:
                sys.exit(0)
            selected_id = dlg.selected_id
    db.set_active_profile(selected_id)
    
    settings.setValue("active_profile_id", selected_id)

    # Migrer les cartes orphelines (V2 → V3)
    db.migrate_orphan_words(db.get_active_profile_id())

    p = db.get_active_profile()

    win = MainWindow()
    win.setWindowTitle(f"Gaku — V3 — {p['name'] if p else ''}")
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
