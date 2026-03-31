"""
database.py — V2 — Couche d'accès aux données (SQLite)
"""
import sqlite3
import csv
import json
from datetime import datetime, timedelta
from pathlib import Path

# ── Chemin DB ─────────────────────────────────────────────────────────────────
# Modifiez DB_PATH si vous voulez un emplacement personnalisé.
# Par défaut : C:\Users\<vous>\.japanese_flashcard\flashcards.db
_CFG_FILE = Path.home() / ".japanese_flashcard" / "config.json"

def _load_cfg() -> dict:
    try:
        return json.loads(_CFG_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}

def _save_cfg(cfg: dict):
    _CFG_FILE.parent.mkdir(parents=True, exist_ok=True)
    _CFG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")

def get_db_path() -> Path:
    cfg = _load_cfg()
    raw = cfg.get("db_path")
    if raw:
        return Path(raw)
    return Path.home() / ".japanese_flashcard" / "flashcards.db"

def set_db_path(p: str):
    cfg = _load_cfg()
    cfg["db_path"] = str(p)
    _save_cfg(cfg)

DB_PATH = get_db_path()   # mis à jour dynamiquement via reload_db_path()

def reload_db_path():
    global DB_PATH
    DB_PATH = get_db_path()

# ── SRS ────────────────────────────────────────────────────────────────────────
SRS_INTERVALS = [0, 1, 3, 7, 14, 30]
MAX_LEVEL = 5

LEVEL_NAMES = {
    0: "Nouveau",
    1: "Débutant",
    2: "En cours",
    3: "Intermédiaire",
    4: "Avancé",
    5: "Maîtrisé",
}

# ── Connexion ──────────────────────────────────────────────────────────────────

def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """Crée / migre les tables."""
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS words (
                id                      INTEGER PRIMARY KEY AUTOINCREMENT,
                kana                    TEXT NOT NULL,
                kanji                   TEXT    DEFAULT '',
                romaji                  TEXT    DEFAULT '',
                traduction              TEXT NOT NULL,
                famille                 TEXT    DEFAULT 'Autre',
                sens_exemple            TEXT    DEFAULT '',
                niveau_maitrise         INTEGER DEFAULT 0,
                date_ajout              TEXT    DEFAULT (datetime('now')),
                date_prochaine_revision TEXT    DEFAULT (datetime('now')),
                total_vus               INTEGER DEFAULT 0,
                total_correct           INTEGER DEFAULT 0,
                focus                   INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS sessions (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                date_debut      TEXT    DEFAULT (datetime('now')),
                date_fin        TEXT,
                mode            TEXT    DEFAULT 'quiz',
                filtre          TEXT    DEFAULT 'all',
                total_questions INTEGER DEFAULT 0,
                total_correct   INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS session_details (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER REFERENCES sessions(id),
                word_id    INTEGER REFERENCES words(id),
                correct    INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS activity_log (
                date          TEXT PRIMARY KEY,
                session_count INTEGER DEFAULT 1,
                correct_count INTEGER DEFAULT 0,
                total_count   INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS paused_session (
                id          INTEGER PRIMARY KEY CHECK (id = 1),
                data        TEXT
            );
        """)
        # Migration : ajouter colonne 'focus' si elle n'existe pas (upgrade V1→V2)
        cols = [r[1] for r in conn.execute("PRAGMA table_info(words)").fetchall()]
        if "focus" not in cols:
            conn.execute("ALTER TABLE words ADD COLUMN focus INTEGER DEFAULT 0")


# ═══ CRUD ══════════════════════════════════════════════════════════════════════

def get_all_words(famille: str | None = None, search: str | None = None,
                  level: int | None = None, focus_only: bool = False):
    with get_connection() as conn:
        query  = "SELECT * FROM words WHERE 1=1"
        params = []
        if famille and famille not in ("Tous", "Toutes les familles"):
            query += " AND famille = ?"; params.append(famille)
        if search:
            like = f"%{search}%"
            query += " AND (kana LIKE ? OR kanji LIKE ? OR traduction LIKE ? OR romaji LIKE ?)"
            params.extend([like, like, like, like])
        if level is not None:
            query += " AND niveau_maitrise = ?"; params.append(level)
        if focus_only:
            query += " AND focus = 1"
        query += " ORDER BY kana"
        return conn.execute(query, params).fetchall()


def get_word_by_id(word_id: int):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM words WHERE id = ?", (word_id,)).fetchone()


def add_word(kana: str, traduction: str, kanji: str = "", romaji: str = "",
             famille: str = "Autre", sens_exemple: str = "") -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO words (kana,kanji,romaji,traduction,famille,sens_exemple) VALUES (?,?,?,?,?,?)",
            (kana.strip(), kanji.strip(), romaji.strip(),
             traduction.strip(), famille.strip() or "Autre", sens_exemple.strip()),
        )
        return cur.lastrowid


def update_word(word_id: int, kana: str, traduction: str, kanji: str = "",
                romaji: str = "", famille: str = "Autre", sens_exemple: str = ""):
    with get_connection() as conn:
        conn.execute(
            """UPDATE words SET kana=?,kanji=?,romaji=?,traduction=?,
               famille=?,sens_exemple=? WHERE id=?""",
            (kana.strip(), kanji.strip(), romaji.strip(),
             traduction.strip(), famille.strip() or "Autre",
             sens_exemple.strip(), word_id),
        )


def delete_word(word_id: int):
    with get_connection() as conn:
        conn.execute("DELETE FROM session_details WHERE word_id = ?", (word_id,))
        conn.execute("DELETE FROM words WHERE id = ?", (word_id,))


def toggle_focus(word_id: int):
    with get_connection() as conn:
        conn.execute("UPDATE words SET focus = 1 - focus WHERE id = ?", (word_id,))


def get_familles() -> list[str]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT famille FROM words WHERE famille != '' ORDER BY famille"
        ).fetchall()
        return [r["famille"] for r in rows]


def count_words() -> int:
    with get_connection() as conn:
        return conn.execute("SELECT COUNT(*) FROM words").fetchone()[0]


# ═══ Session Quiz ══════════════════════════════════════════════════════════════

def get_words_for_session(famille: str | None, limit: int, mode: str,
                          focus_only: bool = False):
    now = datetime.now().isoformat()
    with get_connection() as conn:
        fam_clause   = "AND famille = ?"   if (famille and famille != "Tous") else ""
        focus_clause = "AND focus = 1"     if focus_only else ""
        fam_param    = [famille]           if (famille and famille != "Tous") else []

        if mode == "smart":
            words = conn.execute(
                f"""SELECT * FROM words
                    WHERE date_prochaine_revision <= ? {fam_clause} {focus_clause}
                    ORDER BY niveau_maitrise ASC, date_prochaine_revision ASC LIMIT ?""",
                [now] + fam_param + [limit],
            ).fetchall()
            if len(words) < limit:
                already = [w["id"] for w in words] or [0]
                ph = ",".join("?" * len(already))
                more = conn.execute(
                    f"""SELECT * FROM words
                        WHERE id NOT IN ({ph}) {fam_clause} {focus_clause}
                        ORDER BY RANDOM() LIMIT ?""",
                    already + fam_param + [limit - len(words)],
                ).fetchall()
                words = list(words) + list(more)
        else:
            words = conn.execute(
                f"SELECT * FROM words WHERE 1=1 {fam_clause} {focus_clause} ORDER BY RANDOM() LIMIT ?",
                fam_param + [limit],
            ).fetchall()
        return words


def get_distractors(correct_word, count: int = 3):
    with get_connection() as conn:
        dist = conn.execute(
            "SELECT * FROM words WHERE famille=? AND id!=? ORDER BY RANDOM() LIMIT ?",
            (correct_word["famille"], correct_word["id"], count),
        ).fetchall()
        if len(dist) < count:
            needed = count - len(dist)
            excl   = [correct_word["id"]] + [d["id"] for d in dist]
            ph     = ",".join("?" * len(excl))
            more   = conn.execute(
                f"SELECT * FROM words WHERE id NOT IN ({ph}) ORDER BY RANDOM() LIMIT ?",
                excl + [needed],
            ).fetchall()
            dist = list(dist) + list(more)
        return dist


# ═══ SRS ═══════════════════════════════════════════════════════════════════════

def update_word_after_answer(word_id: int, correct: bool):
    with get_connection() as conn:
        word = conn.execute("SELECT * FROM words WHERE id=?", (word_id,)).fetchone()
        if not word:
            return
        cur     = word["niveau_maitrise"]
        new_lvl = min(cur + 1, MAX_LEVEL) if correct else max(cur - 1, 0)
        days    = SRS_INTERVALS[new_lvl]
        next_rev= (datetime.now() + timedelta(days=days)).isoformat()
        conn.execute(
            """UPDATE words SET niveau_maitrise=?,date_prochaine_revision=?,
               total_vus=total_vus+1,total_correct=total_correct+? WHERE id=?""",
            (new_lvl, next_rev, 1 if correct else 0, word_id),
        )


def set_word_level(word_id: int, new_level: int):
    new_level = max(0, min(new_level, MAX_LEVEL))
    next_rev  = (datetime.now() + timedelta(days=SRS_INTERVALS[new_level])).isoformat()
    with get_connection() as conn:
        conn.execute(
            "UPDATE words SET niveau_maitrise=?,date_prochaine_revision=? WHERE id=?",
            (new_level, next_rev, word_id),
        )


# ═══ Import CSV / Excel ════════════════════════════════════════════════════════

_COL_ALIASES = {
    "kana":       ["kana", "hiragana", "katakana"],
    "kanji":      ["kanji"],
    "romaji":     ["romaji", "romanji", "roman", "rōmaji"],
    "traduction": ["traduction", "translation", "français", "francais", "meaning", "fr"],
    "famille":    ["famille", "type", "category", "catégorie", "categorie"],
    "sens_exemple":["sens", "exemple", "example", "note", "notes"],
}

def _map_headers(headers: list[str]) -> dict:
    low = [h.lower().strip() for h in headers]
    mapping = {}
    for field, aliases in _COL_ALIASES.items():
        for alias in aliases:
            for i, h in enumerate(low):
                if alias in h:
                    mapping[field] = headers[i]; break
            if field in mapping:
                break
    return mapping


def import_from_csv(filepath: str) -> tuple[int, int, list[str]]:
    added, skipped, errors = 0, 0, []
    try:
        for enc in ("utf-8-sig","utf-8","latin-1","cp1252"):
            try:
                open(filepath, "r", encoding=enc).read(512)
                encoding = enc; break
            except UnicodeDecodeError:
                continue
        else:
            return 0, 0, ["Encodage inconnu."]

        with open(filepath, "r", encoding=encoding) as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                return 0, 0, ["Fichier CSV vide."]
            col = _map_headers(list(reader.fieldnames))
            if "kana" not in col or "traduction" not in col:
                return 0, 0, [f"Colonnes introuvables. Détectées : {', '.join(reader.fieldnames)}"]

            with get_connection() as conn:
                for row in reader:
                    kana = row.get(col["kana"], "").strip()
                    trad = row.get(col.get("traduction",""), "").strip()
                    if not kana or not trad: skipped += 1; continue
                    if conn.execute("SELECT id FROM words WHERE kana=? AND traduction=?",
                                    (kana, trad)).fetchone():
                        skipped += 1; continue
                    conn.execute(
                        "INSERT INTO words(kana,kanji,romaji,traduction,famille,sens_exemple) VALUES(?,?,?,?,?,?)",
                        (kana,
                         row.get(col.get("kanji",""),"").strip(),
                         row.get(col.get("romaji",""),"").strip(),
                         trad,
                         row.get(col.get("famille",""),"Autre").strip() or "Autre",
                         row.get(col.get("sens_exemple",""),"").strip()),
                    )
                    added += 1
    except Exception as e:
        errors.append(str(e))
    return added, skipped, errors


def import_from_excel(filepath: str) -> tuple[int, int, list[str]]:
    try:
        import openpyxl
    except ImportError:
        return 0, 0, ["openpyxl non installé. pip install openpyxl"]
    try:
        wb   = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
        rows = list(wb.active.iter_rows(values_only=True))
        if not rows: return 0, 0, ["Feuille vide."]
        headers = [str(h).strip() if h else "" for h in rows[0]]
        col     = _map_headers(headers)
        if "kana" not in col or "traduction" not in col:
            return 0, 0, [f"Colonnes introuvables. Détectées : {', '.join(headers)}"]
        col_idx = {f: headers.index(h) for f, h in col.items() if h in headers}
        added, skipped, errors = 0, 0, []
        with get_connection() as conn:
            for row in rows[1:]:
                def cell(f):
                    i = col_idx.get(f)
                    return str(row[i]).strip() if i is not None and row[i] is not None else ""
                kana = cell("kana"); trad = cell("traduction")
                if not kana or not trad: skipped += 1; continue
                if conn.execute("SELECT id FROM words WHERE kana=? AND traduction=?",
                                (kana,trad)).fetchone():
                    skipped += 1; continue
                conn.execute(
                    "INSERT INTO words(kana,kanji,romaji,traduction,famille,sens_exemple) VALUES(?,?,?,?,?,?)",
                    (kana,cell("kanji"),cell("romaji"),trad,cell("famille") or "Autre",cell("sens_exemple")),
                )
                added += 1
        return added, skipped, errors
    except Exception as e:
        return 0, 0, [str(e)]


# ═══ Sessions ══════════════════════════════════════════════════════════════════

def create_session(mode: str, filtre: str) -> int:
    with get_connection() as conn:
        return conn.execute(
            "INSERT INTO sessions(mode,filtre) VALUES(?,?)", (mode,filtre)
        ).lastrowid


def finish_session(session_id: int, total_q: int, total_correct: int):
    with get_connection() as conn:
        conn.execute(
            "UPDATE sessions SET date_fin=datetime('now'),total_questions=?,total_correct=? WHERE id=?",
            (total_q, total_correct, session_id),
        )
    _log_activity(total_correct, total_q)


def add_session_detail(session_id: int, word_id: int, correct: bool):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO session_details(session_id,word_id,correct) VALUES(?,?,?)",
            (session_id, word_id, 1 if correct else 0),
        )


def get_session_details(session_id: int) -> list[dict]:
    """Retourne les détails d'une session : chaque mot avec son résultat."""
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT sd.word_id, w.kana, w.kanji, w.traduction, w.famille, sd.correct
               FROM session_details sd
               JOIN words w ON w.id = sd.word_id
               WHERE sd.session_id = ?
               ORDER BY sd.id""",
            (session_id,),
        ).fetchall()
        return [dict(r) for r in rows]

# ═══ Pause / Reprise ═══════════════════════════════════════════════════════════

def save_paused_session(data: dict):
    js = json.dumps(data)
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO paused_session(id,data) VALUES(1,?)", (js,)
        )


def load_paused_session() -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT data FROM paused_session WHERE id=1").fetchone()
        return json.loads(row["data"]) if row else None


def clear_paused_session():
    with get_connection() as conn:
        conn.execute("DELETE FROM paused_session WHERE id=1")


# ═══ Activity log & Heatmap ════════════════════════════════════════════════════

def _log_activity(correct: int, total: int):
    today = datetime.now().strftime("%Y-%m-%d")
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT * FROM activity_log WHERE date=?", (today,)
        ).fetchone()
        if existing:
            conn.execute(
                """UPDATE activity_log SET
                   session_count=session_count+1,
                   correct_count=correct_count+?,
                   total_count=total_count+?
                   WHERE date=?""",
                (correct, total, today),
            )
        else:
            conn.execute(
                "INSERT INTO activity_log(date,session_count,correct_count,total_count) VALUES(?,1,?,?)",
                (today, correct, total),
            )


def get_activity_log(days: int = 56) -> dict[str, int]:
    """Retourne {date_str: total_questions} pour les N derniers jours."""
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT date, total_count FROM activity_log WHERE date >= ? ORDER BY date",
            (since,),
        ).fetchall()
        return {r["date"]: r["total_count"] for r in rows}


# ═══ Statistiques ══════════════════════════════════════════════════════════════

def get_stats() -> dict:
    with get_connection() as conn:
        total     = conn.execute("SELECT COUNT(*) FROM words").fetchone()[0]
        by_level  = conn.execute(
            "SELECT niveau_maitrise, COUNT(*) c FROM words GROUP BY niveau_maitrise ORDER BY niveau_maitrise"
        ).fetchall()
        by_famille= conn.execute(
            "SELECT famille, COUNT(*) c FROM words GROUP BY famille ORDER BY c DESC LIMIT 10"
        ).fetchall()
        sessions  = conn.execute(
            "SELECT * FROM sessions WHERE date_fin IS NOT NULL ORDER BY date_debut DESC LIMIT 50"
        ).fetchall()
        due_today = conn.execute(
            "SELECT COUNT(*) FROM words WHERE date_prochaine_revision <= datetime('now')"
        ).fetchone()[0]
        focus_cnt = conn.execute("SELECT COUNT(*) FROM words WHERE focus=1").fetchone()[0]
    return {
        "total":      total,
        "due_today":  due_today,
        "focus_count":focus_cnt,
        "by_level":   [(r["niveau_maitrise"], r["c"]) for r in by_level],
        "by_famille": [(r["famille"], r["c"]) for r in by_famille],
        "sessions":   [dict(r) for r in sessions],
    }

def delete_session(session_id: int):
    """Supprime une session spécifique et tous ses détails."""
    conn = get_connection() 
    c = conn.cursor()
    c.execute("DELETE FROM session_details WHERE session_id = ?", (session_id,))
    c.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    conn.commit()

def clear_all_sessions():
    """Supprime l'intégralité de l'historique des sessions."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM session_details")
    c.execute("DELETE FROM sessions")
    conn.commit()