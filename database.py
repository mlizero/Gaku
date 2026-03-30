"""
database.py — Couche d'accès aux données (SQLite)
"""
import sqlite3
import csv
from datetime import datetime, timedelta
from pathlib import Path

# DB_PATH = Path.home() / ".japanese_flashcard" / "flashcards.db"
DB_PATH = Path(r"C:\Users\Utilisateur\Desktop\script perso\script japonais\files") / ".japanese_flashcard" / "flashcards.db"

# SRS : intervalles de révision en jours par niveau (0-5)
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


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Crée les tables si elles n'existent pas encore."""
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS words (
                id                    INTEGER PRIMARY KEY AUTOINCREMENT,
                kana                  TEXT NOT NULL,
                kanji                 TEXT    DEFAULT '',
                romaji                TEXT    DEFAULT '',
                traduction            TEXT NOT NULL,
                famille               TEXT    DEFAULT 'Autre',
                sens_exemple          TEXT    DEFAULT '',
                niveau_maitrise       INTEGER DEFAULT 0,
                date_ajout            TEXT    DEFAULT (datetime('now')),
                date_prochaine_revision TEXT  DEFAULT (datetime('now')),
                total_vus             INTEGER DEFAULT 0,
                total_correct         INTEGER DEFAULT 0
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
        """)


# ─── Lecture ───────────────────────────────────────────────────────────────────

def get_all_words(famille: str | None = None, search: str | None = None):
    with get_connection() as conn:
        query = "SELECT * FROM words WHERE 1=1"
        params = []
        if famille and famille != "Tous":
            query += " AND famille = ?"
            params.append(famille)
        if search:
            like = f"%{search}%"
            query += " AND (kana LIKE ? OR kanji LIKE ? OR traduction LIKE ? OR romaji LIKE ?)"
            params.extend([like, like, like, like])
        query += " ORDER BY kana"
        return conn.execute(query, params).fetchall()


def get_word_by_id(word_id: int):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM words WHERE id = ?", (word_id,)).fetchone()


def get_familles() -> list[str]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT famille FROM words WHERE famille != '' ORDER BY famille"
        ).fetchall()
        return [r["famille"] for r in rows]


def count_words() -> int:
    with get_connection() as conn:
        return conn.execute("SELECT COUNT(*) FROM words").fetchone()[0]


# ─── Session Quiz ──────────────────────────────────────────────────────────────

def get_words_for_session(famille: str | None, limit: int, mode: str):
    """Retourne les mots pour une session de quiz."""
    now = datetime.now().isoformat()
    with get_connection() as conn:
        fam_clause = "AND famille = ?" if (famille and famille != "Tous") else ""
        fam_param = [famille] if (famille and famille != "Tous") else []

        if mode == "smart":
            # Priorité aux cartes dues, triées par niveau puis date
            words = conn.execute(
                f"""SELECT * FROM words
                    WHERE date_prochaine_revision <= ? {fam_clause}
                    ORDER BY niveau_maitrise ASC, date_prochaine_revision ASC
                    LIMIT ?""",
                [now] + fam_param + [limit],
            ).fetchall()

            # Compléter si insuffisant
            if len(words) < limit:
                already = [w["id"] for w in words] or [0]
                ph = ",".join("?" * len(already))
                more = conn.execute(
                    f"""SELECT * FROM words
                        WHERE id NOT IN ({ph}) {fam_clause}
                        ORDER BY RANDOM() LIMIT ?""",
                    already + fam_param + [limit - len(words)],
                ).fetchall()
                words = list(words) + list(more)
        else:
            # Aléatoire / infini
            words = conn.execute(
                f"SELECT * FROM words WHERE 1=1 {fam_clause} ORDER BY RANDOM() LIMIT ?",
                fam_param + [limit],
            ).fetchall()

        return words


def get_distractors(correct_word, count: int = 3):
    """Smart distractors : même famille d'abord, puis aléatoire en complément."""
    with get_connection() as conn:
        distractors = conn.execute(
            "SELECT * FROM words WHERE famille = ? AND id != ? ORDER BY RANDOM() LIMIT ?",
            (correct_word["famille"], correct_word["id"], count),
        ).fetchall()

        if len(distractors) < count:
            needed = count - len(distractors)
            excl = [correct_word["id"]] + [d["id"] for d in distractors]
            ph = ",".join("?" * len(excl))
            more = conn.execute(
                f"SELECT * FROM words WHERE id NOT IN ({ph}) ORDER BY RANDOM() LIMIT ?",
                excl + [needed],
            ).fetchall()
            distractors = list(distractors) + list(more)

        return distractors


# ─── SRS ───────────────────────────────────────────────────────────────────────

def update_word_after_answer(word_id: int, correct: bool):
    """Met à jour le niveau SRS et la prochaine date de révision."""
    with get_connection() as conn:
        word = conn.execute("SELECT * FROM words WHERE id = ?", (word_id,)).fetchone()
        if not word:
            return
        current = word["niveau_maitrise"]
        new_level = min(current + 1, MAX_LEVEL) if correct else max(current - 1, 0)
        days = SRS_INTERVALS[new_level]
        next_rev = (datetime.now() + timedelta(days=days)).isoformat()
        conn.execute(
            """UPDATE words SET
                   niveau_maitrise = ?,
                   date_prochaine_revision = ?,
                   total_vus = total_vus + 1,
                   total_correct = total_correct + ?
               WHERE id = ?""",
            (new_level, next_rev, 1 if correct else 0, word_id),
        )


def set_word_level(word_id: int, new_level: int):
    """Modification manuelle du niveau SRS."""
    new_level = max(0, min(new_level, MAX_LEVEL))
    days = SRS_INTERVALS[new_level]
    next_rev = (datetime.now() + timedelta(days=days)).isoformat()
    with get_connection() as conn:
        conn.execute(
            "UPDATE words SET niveau_maitrise = ?, date_prochaine_revision = ? WHERE id = ?",
            (new_level, next_rev, word_id),
        )


# ─── Import CSV/Excel ──────────────────────────────────────────────────────────

_COL_ALIASES = {
    "kana":        ["kana", "hiragana", "katakana"],
    "kanji":       ["kanji"],
    "romaji":      ["romaji", "romanji", "roman", "rōmaji"],
    "traduction":  ["traduction", "translation", "français", "francais", "meaning", "fr"],
    "famille":     ["famille", "type", "category", "catégorie", "categorie"],
    "sens_exemple":["sens", "exemple", "example", "note", "notes"],
}


def _map_headers(headers: list[str]) -> dict:
    """Associe les noms de colonnes du fichier aux champs internes."""
    low = [h.lower().strip() for h in headers]
    mapping = {}
    for field, aliases in _COL_ALIASES.items():
        for alias in aliases:
            for i, h in enumerate(low):
                if alias in h:
                    mapping[field] = headers[i]
                    break
            if field in mapping:
                break
    return mapping


def import_from_csv(filepath: str) -> tuple[int, int, list[str]]:
    """
    Importe depuis un CSV (UTF-8 ou Excel-exporté).
    Retourne (ajoutés, ignorés, erreurs).
    """
    added, skipped, errors = 0, 0, []
    try:
        # Détection encodage
        for enc in ("utf-8-sig", "utf-8", "latin-1", "cp1252"):
            try:
                with open(filepath, "r", encoding=enc) as f:
                    sample = f.read(2048)
                encoding = enc
                break
            except UnicodeDecodeError:
                continue
        else:
            return 0, 0, ["Impossible de lire le fichier (encodage inconnu)."]

        with open(filepath, "r", encoding=encoding) as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                return 0, 0, ["Fichier CSV vide ou sans en-têtes."]
            col = _map_headers(list(reader.fieldnames))

            if "kana" not in col or "traduction" not in col:
                return 0, 0, [
                    f"Colonnes 'kana' et 'traduction' introuvables.\n"
                    f"Colonnes détectées : {', '.join(reader.fieldnames)}"
                ]

            with get_connection() as conn:
                for row in reader:
                    kana       = row.get(col["kana"], "").strip()
                    traduction = row.get(col.get("traduction", ""), "").strip()
                    if not kana or not traduction:
                        skipped += 1
                        continue
                    exists = conn.execute(
                        "SELECT id FROM words WHERE kana = ? AND traduction = ?",
                        (kana, traduction),
                    ).fetchone()
                    if exists:
                        skipped += 1
                        continue
                    conn.execute(
                        """INSERT INTO words
                               (kana, kanji, romaji, traduction, famille, sens_exemple)
                           VALUES (?, ?, ?, ?, ?, ?)""",
                        (
                            kana,
                            row.get(col.get("kanji", ""), "").strip(),
                            row.get(col.get("romaji", ""), "").strip(),
                            traduction,
                            row.get(col.get("famille", ""), "Autre").strip() or "Autre",
                            row.get(col.get("sens_exemple", ""), "").strip(),
                        ),
                    )
                    added += 1

    except Exception as e:
        errors.append(str(e))

    return added, skipped, errors


def import_from_excel(filepath: str) -> tuple[int, int, list[str]]:
    """Importe depuis un fichier .xlsx (nécessite openpyxl)."""
    try:
        import openpyxl
    except ImportError:
        return 0, 0, ["openpyxl non installé. Lancez : pip install openpyxl"]

    try:
        wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
        ws = wb.active
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            return 0, 0, ["Feuille Excel vide."]

        headers = [str(h).strip() if h else "" for h in rows[0]]
        col = _map_headers(headers)
        if "kana" not in col or "traduction" not in col:
            return 0, 0, [
                f"Colonnes introuvables.\nEn-têtes détectés : {', '.join(headers)}"
            ]

        # Construire des DictRow
        col_idx = {field: headers.index(excel_col)
                   for field, excel_col in col.items()
                   if excel_col in headers}
        added, skipped, errors = 0, 0, []
        with get_connection() as conn:
            for row in rows[1:]:
                def cell(field):
                    i = col_idx.get(field)
                    return str(row[i]).strip() if i is not None and row[i] is not None else ""

                kana       = cell("kana")
                traduction = cell("traduction")
                if not kana or not traduction:
                    skipped += 1
                    continue
                exists = conn.execute(
                    "SELECT id FROM words WHERE kana = ? AND traduction = ?",
                    (kana, traduction),
                ).fetchone()
                if exists:
                    skipped += 1
                    continue
                conn.execute(
                    """INSERT INTO words
                           (kana, kanji, romaji, traduction, famille, sens_exemple)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (kana,
                     cell("kanji"),
                     cell("romaji"),
                     traduction,
                     cell("famille") or "Autre",
                     cell("sens_exemple")),
                )
                added += 1
        return added, skipped, errors
    except Exception as e:
        return 0, 0, [str(e)]


# ─── Sessions ──────────────────────────────────────────────────────────────────

def create_session(mode: str, filtre: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO sessions (mode, filtre) VALUES (?, ?)", (mode, filtre)
        )
        return cur.lastrowid


def finish_session(session_id: int, total_q: int, total_correct: int):
    with get_connection() as conn:
        conn.execute(
            """UPDATE sessions SET
                   date_fin = datetime('now'),
                   total_questions = ?,
                   total_correct = ?
               WHERE id = ?""",
            (total_q, total_correct, session_id),
        )


def add_session_detail(session_id: int, word_id: int, correct: bool):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO session_details (session_id, word_id, correct) VALUES (?, ?, ?)",
            (session_id, word_id, 1 if correct else 0),
        )


# ─── Statistiques ──────────────────────────────────────────────────────────────

def get_stats() -> dict:
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM words").fetchone()[0]
        by_level = conn.execute(
            "SELECT niveau_maitrise, COUNT(*) c FROM words GROUP BY niveau_maitrise ORDER BY niveau_maitrise"
        ).fetchall()
        by_famille = conn.execute(
            "SELECT famille, COUNT(*) c FROM words GROUP BY famille ORDER BY c DESC LIMIT 10"
        ).fetchall()
        sessions = conn.execute(
            "SELECT * FROM sessions WHERE date_fin IS NOT NULL ORDER BY date_debut DESC LIMIT 10"
        ).fetchall()
        due_today = conn.execute(
            "SELECT COUNT(*) FROM words WHERE date_prochaine_revision <= datetime('now')"
        ).fetchone()[0]

    return {
        "total":      total,
        "due_today":  due_today,
        "by_level":   [(r["niveau_maitrise"], r["c"]) for r in by_level],
        "by_famille": [(r["famille"], r["c"]) for r in by_famille],
        "sessions":   [dict(r) for r in sessions],
    }
