"""
database.py — Gaku V3 — Profiles, Decks, Cards, SRS, Sessions
Migration transparente depuis V2 (ajout de colonnes si nécessaire).
"""
import sys, sqlite3, csv, json, random
from datetime import datetime, timedelta
from pathlib import Path

import lib_deck

import re as _re

# Suffixes pluriels FR courants à neutraliser pour la comparaison
_PLURAL_SUFFIXES = ["s", "x"]

def _normalize_for_dup_check(text: str) -> str:
    """Normalise un texte pour la comparaison anti-doublon :
    minuscule, strip, retire un 's'/'x' final isolé (pluriel simple)."""
    if not text:
        return ""
    t = text.strip().lower()
    t = _re.sub(r"\s+", " ", t)
    # Retire un pluriel simple en fin de mot (arbre/arbres, animal/animaux non géré ici volontairement)
    if len(t) > 3 and t[-1] in ("s", "x"):
        t = t[:-1]
    return t

def find_similar_words(deck_id, kana="", kanji="", romaji="", traduction=""):
    """
    Cherche des mots existants dans le deck qui ressemblent à ceux fournis
    (insensible à la casse et au pluriel simple), sur kana/kanji/romaji/traduction.
    Retourne la liste des mots (dict) jugés similaires.
    """
    if not deck_id:
        return []
    norm_kana  = _normalize_for_dup_check(kana)
    norm_kanji = _normalize_for_dup_check(kanji)
    norm_romaji = _normalize_for_dup_check(romaji)
    norm_trad  = _normalize_for_dup_check(traduction)

    if not any([norm_kana, norm_kanji, norm_romaji, norm_trad]):
        return []

    with get_connection() as c:
        existing = c.execute(
            "SELECT * FROM words WHERE deck_id=?", (deck_id,)
        ).fetchall()

    matches = []
    for w in existing:
        ek = _normalize_for_dup_check(w["kana"])
        ej = _normalize_for_dup_check(w["kanji"])
        er = _normalize_for_dup_check(w["romaji"])
        et = _normalize_for_dup_check(w["traduction"])

        same_kana    = norm_kana and ek and norm_kana == ek
        same_kanji   = norm_kanji and ej and norm_kanji == ej
        same_romaji  = norm_romaji and er and norm_romaji == er
        same_trad    = norm_trad and et and norm_trad == et

        if same_kana or same_kanji or same_romaji or same_trad:
            matches.append(dict(w))

    return matches

_CFG_FILE = Path.home() / ".gaku" / "config.json"

def _load_cfg() -> dict:
    try: return json.loads(_CFG_FILE.read_text(encoding="utf-8"))
    except Exception: return {}

def _save_cfg(cfg: dict):
    _CFG_FILE.parent.mkdir(parents=True, exist_ok=True)
    _CFG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")

def get_db_path() -> Path:
    cfg = _load_cfg()
    raw = cfg.get("db_path")
    if raw: return Path(raw)
    return Path.home() / ".gaku" / "gaku_v3.db"

def set_db_path(p: str):
    cfg = _load_cfg(); cfg["db_path"] = str(p); _save_cfg(cfg)

DB_PATH = get_db_path()

def reload_db_path():
    global DB_PATH; DB_PATH = get_db_path()

SRS_INTERVALS = [0, 1, 3, 7, 14, 30]
MAX_LEVEL = 5
LEVEL_NAMES = {0:"Nouveau",1:"Débutant",2:"En cours",3:"Intermédiaire",4:"Avancé",5:"Maîtrisé"}

_active_profile_id = None
_active_deck_id = None

def set_active_profile(pid): global _active_profile_id; _active_profile_id = pid
def get_active_profile_id(): return _active_profile_id
def set_active_deck(did): global _active_deck_id; _active_deck_id = did
def get_active_deck_id(): return _active_deck_id

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH)); conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL"); conn.execute("PRAGMA foreign_keys=ON"); return conn

def init_db():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE,
            avatar TEXT DEFAULT '🎓', created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS decks (
            id INTEGER PRIMARY KEY AUTOINCREMENT, profile_id INTEGER NOT NULL,
            name TEXT NOT NULL, description TEXT DEFAULT '', is_library INTEGER DEFAULT 0,
            is_favorite INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(profile_id) REFERENCES profiles(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS words (
            id INTEGER PRIMARY KEY AUTOINCREMENT, deck_id INTEGER DEFAULT NULL,
            kana TEXT NOT NULL, kanji TEXT DEFAULT '', romaji TEXT DEFAULT '',
            traduction TEXT NOT NULL, famille TEXT DEFAULT 'Autre', sens_exemple TEXT DEFAULT '',
            niveau_maitrise INTEGER DEFAULT 0, date_ajout TEXT DEFAULT (datetime('now')),
            date_prochaine_revision TEXT DEFAULT (datetime('now')),
            total_vus INTEGER DEFAULT 0, total_correct INTEGER DEFAULT 0, focus INTEGER DEFAULT 0,
            FOREIGN KEY(deck_id) REFERENCES decks(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT, profile_id INTEGER DEFAULT NULL,
            date_debut TEXT DEFAULT (datetime('now')), date_fin TEXT,
            mode TEXT DEFAULT 'quiz', filtre TEXT DEFAULT 'all',
            total_questions INTEGER DEFAULT 0, total_correct INTEGER DEFAULT 0,
            config TEXT DEFAULT '{}', state TEXT, status TEXT DEFAULT 'finished',
            FOREIGN KEY(profile_id) REFERENCES profiles(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS session_details (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER REFERENCES sessions(id) ON DELETE CASCADE,
            word_id INTEGER REFERENCES words(id) ON DELETE CASCADE, correct INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS activity_log (
            date TEXT PRIMARY KEY, profile_id INTEGER DEFAULT NULL,
            session_count INTEGER DEFAULT 1, correct_count INTEGER DEFAULT 0, total_count INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS grammar_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT, profile_id INTEGER NOT NULL,
            lesson_id TEXT NOT NULL, completed INTEGER DEFAULT 0, score INTEGER DEFAULT 0,
            UNIQUE(profile_id, lesson_id), FOREIGN KEY(profile_id) REFERENCES profiles(id) ON DELETE CASCADE
        );
        """)
        # Migrations V2→V3
        cols_w = {r[1] for r in conn.execute("PRAGMA table_info(words)").fetchall()}
        if "deck_id" not in cols_w: conn.execute("ALTER TABLE words ADD COLUMN deck_id INTEGER DEFAULT NULL")
        if "focus" not in cols_w: conn.execute("ALTER TABLE words ADD COLUMN focus INTEGER DEFAULT 0")
        cols_s = {r[1] for r in conn.execute("PRAGMA table_info(sessions)").fetchall()}
        for col, default in [("config","'{}'"),("state","NULL"),("status","'finished'"),("profile_id","NULL")]:
            if col not in cols_s:
                try: conn.execute(f"ALTER TABLE sessions ADD COLUMN {col} TEXT DEFAULT {default}")
                except: pass
        cols_a = {r[1] for r in conn.execute("PRAGMA table_info(activity_log)").fetchall()}
        cols_d = {r[1] for r in conn.execute("PRAGMA table_info(decks)").fetchall()}
        if "is_favorite" not in cols_d:
            conn.execute("ALTER TABLE decks ADD COLUMN is_favorite INTEGER DEFAULT 0")
        if "profile_id" not in cols_a:
            try: conn.execute("ALTER TABLE activity_log ADD COLUMN profile_id INTEGER DEFAULT NULL")
            except: pass

# ═══ Profiles ══════════════════════════════════════════════
def get_profiles():
    with get_connection() as c: return [dict(r) for r in c.execute("SELECT * FROM profiles ORDER BY name").fetchall()]
def create_profile(name):
    with get_connection() as c: return c.execute("INSERT INTO profiles(name) VALUES(?)", (name.strip(),)).lastrowid
def delete_profile(pid):
    with get_connection() as c: c.execute("DELETE FROM profiles WHERE id=?", (pid,))
def rename_profile(pid, new_name):
    with get_connection() as c: c.execute("UPDATE profiles SET name=? WHERE id=?", (new_name.strip(), pid))
def get_active_profile():
    if not _active_profile_id: return None
    with get_connection() as c:
        r = c.execute("SELECT * FROM profiles WHERE id=?", (_active_profile_id,)).fetchone()
        return dict(r) if r else None

# ═══ Decks ═════════════════════════════════════════════════
def get_decks(profile_id=None):
    pid = profile_id or _active_profile_id
    if not pid: return []
    with get_connection() as c:
        return [dict(r) for r in c.execute(
            "SELECT d.*, COUNT(w.id) as card_count FROM decks d LEFT JOIN words w ON w.deck_id=d.id WHERE d.profile_id=? GROUP BY d.id ORDER BY d.is_favorite DESC, d.name ASC", (pid,)
        ).fetchall()]
    
def create_deck(name, description="", profile_id=None, is_library=0):
    pid = profile_id or _active_profile_id
    with get_connection() as c: return c.execute("INSERT INTO decks(profile_id,name,description,is_library) VALUES(?,?,?,?)", (pid, name.strip(), description.strip(), is_library)).lastrowid

def delete_deck(deck_id):
    with get_connection() as c: c.execute("DELETE FROM decks WHERE id=?", (deck_id,))

def rename_deck(deck_id, new_name):
    with get_connection() as c: c.execute("UPDATE decks SET name=? WHERE id=?", (new_name.strip(), deck_id))

def get_deck_by_id(deck_id):
    with get_connection() as c:
        r = c.execute("SELECT * FROM decks WHERE id=?", (deck_id,)).fetchone()
        return dict(r) if r else None
    
def toggle_favorite_deck(deck_id):
    with get_connection() as c:
        c.execute("UPDATE decks SET is_favorite=1-is_favorite WHERE id=?", (deck_id,))

# ═══ Export/Import Deck ════════════════════════════════════
def export_deck_to_csv(deck_id, filepath):
    with get_connection() as c:
        words = c.execute("SELECT kana,kanji,romaji,traduction,famille,sens_exemple FROM words WHERE deck_id=?", (deck_id,)).fetchall()
    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["kana","kanji","romaji","traduction","famille","sens_exemple"])
        for word in words: w.writerow([word["kana"],word["kanji"],word["romaji"],word["traduction"],word["famille"],word["sens_exemple"]])
    return len(words)
def export_deck_to_json(deck_id, filepath):
    with get_connection() as c:
        deck = c.execute("SELECT name,description FROM decks WHERE id=?", (deck_id,)).fetchone()
        words = c.execute("SELECT kana,kanji,romaji,traduction,famille,sens_exemple FROM words WHERE deck_id=?", (deck_id,)).fetchall()
    data = {"gaku_version":3, "deck_name":deck["name"] if deck else "Export", "deck_description":deck["description"] if deck else "", "cards":[dict(w) for w in words]}
    Path(filepath).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"); return len(words)
def import_deck_from_json(filepath, profile_id=None):
    pid = profile_id or _active_profile_id
    data = json.loads(Path(filepath).read_text(encoding="utf-8"))
    did = create_deck(data.get("deck_name", Path(filepath).stem), data.get("deck_description",""), pid)
    added = 0
    with get_connection() as c:
        for card in data.get("cards", []):
            kana=card.get("kana","").strip(); trad=card.get("traduction","").strip()
            if not kana or not trad: continue
            c.execute("INSERT INTO words(deck_id,kana,kanji,romaji,traduction,famille,sens_exemple) VALUES(?,?,?,?,?,?,?)",
                (did,kana,card.get("kanji",""),card.get("romaji",""),trad,card.get("famille","Autre"),card.get("sens_exemple","")))
            added+=1
    return did, added

# ═══ Cards CRUD ════════════════════════════════════════════
def get_all_words(deck_id=None, famille=None, search=None, level=None, focus_only=False):
    with get_connection() as conn:
        q="SELECT * FROM words WHERE 1=1"; p=[]
        if deck_id: q+=" AND deck_id=?"; p.append(deck_id)
        if famille and famille not in ("Tous","Toutes les familles"): q+=" AND famille=?"; p.append(famille)
        if search:
            like=f"%{search}%"; q+=" AND (kana LIKE ? OR kanji LIKE ? OR traduction LIKE ? OR romaji LIKE ?)"; p.extend([like]*4)
        if level is not None: q+=" AND niveau_maitrise=?"; p.append(level)
        if focus_only: q+=" AND focus=1"
        q+=" ORDER BY kana"
        return [dict(r) for r in conn.execute(q,p).fetchall()]
def get_word_by_id(word_id):
    with get_connection() as c:
        r=c.execute("SELECT * FROM words WHERE id=?",(word_id,)).fetchone(); return dict(r) if r else None
def add_word(kana, traduction, kanji="", romaji="", famille="Autre", sens_exemple="", deck_id=None):
    did = deck_id or _active_deck_id
    with get_connection() as c:
        return c.execute("INSERT INTO words(deck_id,kana,kanji,romaji,traduction,famille,sens_exemple) VALUES(?,?,?,?,?,?,?)",
            (did, kana.strip(), kanji.strip(), romaji.strip(), traduction.strip(), famille.strip() or "Autre", sens_exemple.strip())).lastrowid
def update_word(word_id, kana, traduction, kanji="", romaji="", famille="Autre", sens_exemple=""):
    with get_connection() as c:
        c.execute("UPDATE words SET kana=?,kanji=?,romaji=?,traduction=?,famille=?,sens_exemple=? WHERE id=?",
            (kana.strip(),kanji.strip(),romaji.strip(),traduction.strip(),famille.strip() or "Autre",sens_exemple.strip(),word_id))
def delete_word(word_id):
    with get_connection() as c: c.execute("DELETE FROM session_details WHERE word_id=?",(word_id,)); c.execute("DELETE FROM words WHERE id=?",(word_id,))
def delete_words(word_ids):
    if not word_ids: return
    with get_connection() as c:
        ph=",".join("?"*len(word_ids)); c.execute(f"DELETE FROM session_details WHERE word_id IN ({ph})",word_ids); c.execute(f"DELETE FROM words WHERE id IN ({ph})",word_ids)
def transfer_words(word_ids, target_deck_id, copy=False):
    if not word_ids: return
    with get_connection() as c:
        if copy:
            for wid in word_ids:
                r=c.execute("SELECT * FROM words WHERE id=?",(wid,)).fetchone()
                if r: c.execute("INSERT INTO words(deck_id,kana,kanji,romaji,traduction,famille,sens_exemple) VALUES(?,?,?,?,?,?,?)",
                    (target_deck_id,r["kana"],r["kanji"],r["romaji"],r["traduction"],r["famille"],r["sens_exemple"]))
        else:
            ph=",".join("?"*len(word_ids)); c.execute(f"UPDATE words SET deck_id=? WHERE id IN ({ph})",[target_deck_id]+list(word_ids))
def toggle_focus(word_id):
    with get_connection() as c: c.execute("UPDATE words SET focus=1-focus WHERE id=?",(word_id,))
def toggle_focus_bulk(word_ids):
    """Bascule le focus individuellement pour chaque mot sélectionné."""
    if not word_ids: return
    with get_connection() as c:
        ph = ",".join("?"*len(word_ids))
        c.execute(f"UPDATE words SET focus=1-focus WHERE id IN ({ph})", list(word_ids))

def set_word_level_bulk(word_ids, new_level: int):
    """Applique un niveau de maîtrise précis à une liste de mots."""
    if not word_ids: return
    new_level = max(0, min(new_level, MAX_LEVEL))
    next_rev = (datetime.now()+timedelta(days=SRS_INTERVALS[new_level])).isoformat()
    with get_connection() as c:
        ph = ",".join("?"*len(word_ids))
        c.execute(f"UPDATE words SET niveau_maitrise=?, date_prochaine_revision=? WHERE id IN ({ph})",
                   [new_level, next_rev]+list(word_ids))
def get_familles(deck_id=None):
    with get_connection() as c:
        if deck_id: rows=c.execute("SELECT DISTINCT famille FROM words WHERE deck_id=? AND famille!='' ORDER BY famille",(deck_id,)).fetchall()
        else: rows=c.execute("SELECT DISTINCT famille FROM words WHERE famille!='' ORDER BY famille").fetchall()
        return [r["famille"] for r in rows]
def count_words(deck_id=None):
    with get_connection() as c:
        if deck_id: return c.execute("SELECT COUNT(*) FROM words WHERE deck_id=?",(deck_id,)).fetchone()[0]
        return c.execute("SELECT COUNT(*) FROM words").fetchone()[0]

# ═══ SRS ═══════════════════════════════════════════════════
def get_words_for_session(famille, limit, mode, focus_only=False, deck_id=None, families_list=None):
    now=datetime.now().isoformat(); did=deck_id or _active_deck_id
    with get_connection() as conn:
        clauses=[]; params=[]
        if did: clauses.append("deck_id=?"); params.append(did)
        if families_list and len(families_list)>0:
            ph=",".join("?"*len(families_list)); clauses.append(f"famille IN ({ph})"); params.extend(families_list)
        elif famille and famille not in ("Tous","all"): clauses.append("famille=?"); params.append(famille)
        if focus_only: clauses.append("focus=1")
        where=" AND ".join(clauses) if clauses else "1=1"
        if mode=="smart":
            words=conn.execute(f"SELECT * FROM words WHERE {where} AND date_prochaine_revision<=? ORDER BY niveau_maitrise ASC, date_prochaine_revision ASC LIMIT ?", params+[now,limit]).fetchall()
            if len(words)<limit:
                already=[w["id"] for w in words] or [0]; ph2=",".join("?"*len(already))
                more=conn.execute(f"SELECT * FROM words WHERE id NOT IN ({ph2}) AND {where} ORDER BY RANDOM() LIMIT ?", already+params+[limit-len(words)]).fetchall()
                words=list(words)+list(more)
        else:
            words=conn.execute(f"SELECT * FROM words WHERE {where} ORDER BY RANDOM() LIMIT ?", params+[limit]).fetchall()
        return [dict(w) for w in words]

def get_distractors(correct_word, count=3, deck_id=None):
    did=deck_id or _active_deck_id
    with get_connection() as conn:
        base = "deck_id=? AND " if did else ""
        bp = [did] if did else []
        dist=conn.execute(f"SELECT * FROM words WHERE {base}famille=? AND id!=? ORDER BY RANDOM() LIMIT ?", bp+[correct_word["famille"],correct_word["id"],count]).fetchall()
        if len(dist)<count:
            excl=[correct_word["id"]]+[d["id"] for d in dist]; ph=",".join("?"*len(excl))
            more=conn.execute(f"SELECT * FROM words WHERE {base}id NOT IN ({ph}) ORDER BY RANDOM() LIMIT ?", bp+excl+[count-len(dist)]).fetchall()
            dist=list(dist)+list(more)
        return [dict(d) for d in dist]

def update_word_after_answer(word_id, correct):
    with get_connection() as conn:
        word=conn.execute("SELECT * FROM words WHERE id=?",(word_id,)).fetchone()
        if not word: return
        cur=word["niveau_maitrise"]; new_lvl=min(cur+1,MAX_LEVEL) if correct else max(cur-1,0)
        next_rev=(datetime.now()+timedelta(days=SRS_INTERVALS[new_lvl])).isoformat()
        conn.execute("UPDATE words SET niveau_maitrise=?,date_prochaine_revision=?,total_vus=total_vus+1,total_correct=total_correct+? WHERE id=?", (new_lvl,next_rev,1 if correct else 0,word_id))

def set_word_level(word_id, new_level):
    new_level=max(0,min(new_level,MAX_LEVEL)); next_rev=(datetime.now()+timedelta(days=SRS_INTERVALS[new_level])).isoformat()
    with get_connection() as c: c.execute("UPDATE words SET niveau_maitrise=?,date_prochaine_revision=? WHERE id=?",(new_level,next_rev,word_id))

def update_srs_anki(word_id, delta):
    with get_connection() as c:
        word=c.execute("SELECT * FROM words WHERE id=?",(word_id,)).fetchone()
        if not word: return
        cur=word["niveau_maitrise"]; new_lvl=max(0,min(cur+delta,MAX_LEVEL))
        next_rev=(datetime.now()+timedelta(days=SRS_INTERVALS[new_lvl])).isoformat()
        c.execute("UPDATE words SET niveau_maitrise=?,date_prochaine_revision=?,total_vus=total_vus+1 WHERE id=?",(new_lvl,next_rev,word_id))

# ═══ Sessions ══════════════════════════════════════════════
def create_session(mode, filtre, config=None):
    pid=_active_profile_id; cfg_str=json.dumps(config) if config else "{}"
    with get_connection() as c: return c.execute("INSERT INTO sessions(profile_id,mode,filtre,config,status) VALUES(?,?,?,?,'in_progress')",(pid,mode,filtre,cfg_str)).lastrowid
def pause_session(session_id, total_q, total_correct, state):
    with get_connection() as c: c.execute("UPDATE sessions SET total_questions=?,total_correct=?,status='paused',state=? WHERE id=?",(total_q,total_correct,json.dumps(state),session_id))
def finish_session(session_id, total_q, total_correct):
    with get_connection() as c: c.execute("UPDATE sessions SET date_fin=datetime('now'),total_questions=?,total_correct=?,status='finished',state=NULL WHERE id=?",(total_q,total_correct,session_id))
    _log_activity(total_correct,total_q)
def add_session_detail(session_id, word_id, correct):
    with get_connection() as c: c.execute("INSERT INTO session_details(session_id,word_id,correct) VALUES(?,?,?)",(session_id,word_id,1 if correct else 0))
def get_session_details(session_id):
    with get_connection() as c:
        return [dict(r) for r in c.execute("SELECT sd.word_id,w.kana,w.kanji,w.traduction,w.famille,sd.correct FROM session_details sd JOIN words w ON w.id=sd.word_id WHERE sd.session_id=? ORDER BY sd.id",(session_id,)).fetchall()]
def delete_session(session_id):
    c=get_connection(); c.execute("DELETE FROM session_details WHERE session_id=?",(session_id,)); c.execute("DELETE FROM sessions WHERE id=?",(session_id,)); c.commit(); c.close()
def clear_all_sessions():
    c=get_connection(); c.execute("DELETE FROM session_details"); c.execute("DELETE FROM sessions"); c.commit(); c.close()

# ═══ Activity & Stats ══════════════════════════════════════
def _log_activity(correct, total):
    today=datetime.now().strftime("%Y-%m-%d"); pid=_active_profile_id
    with get_connection() as c:
        if c.execute("SELECT * FROM activity_log WHERE date=?",(today,)).fetchone():
            c.execute("UPDATE activity_log SET session_count=session_count+1,correct_count=correct_count+?,total_count=total_count+? WHERE date=?",(correct,total,today))
        else: c.execute("INSERT INTO activity_log(date,profile_id,session_count,correct_count,total_count) VALUES(?,?,1,?,?)",(today,pid,correct,total))

def get_activity_log(days: int = 56) -> dict[str, int]:
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    pid = getattr(sys.modules[__name__], "_active_profile_id", None) # Récupération propre
    with get_connection() as conn:
        cols = [r[1] for r in conn.execute("PRAGMA table_info(activity_log)").fetchall()]
        if "profile_id" in cols and pid:
            rows = conn.execute("SELECT date, total_count FROM activity_log WHERE date >= ? AND profile_id = ? ORDER BY date", (since, pid)).fetchall()
        else:
            rows = conn.execute("SELECT date, total_count FROM activity_log WHERE date >= ? ORDER BY date", (since,)).fetchall()
        return {r["date"]: r["total_count"] for r in rows}

def get_current_streak() -> int:
    """Calcule le nombre de jours consécutifs d'activité (jusqu'à aujourd'hui ou hier)."""
    pid = _active_profile_id
    with get_connection() as conn:
        cols = [r[1] for r in conn.execute("PRAGMA table_info(activity_log)").fetchall()]
        if "profile_id" in cols and pid:
            rows = conn.execute("SELECT date FROM activity_log WHERE profile_id=? ORDER BY date DESC", (pid,)).fetchall()
        else:
            rows = conn.execute("SELECT date FROM activity_log ORDER BY date DESC").fetchall()

    dates = {datetime.strptime(r["date"], "%Y-%m-%d").date() for r in rows}
    if not dates:
        return 0

    today = datetime.now().date()
    # Le streak compte si l'utilisateur a joué aujourd'hui OU hier (pour ne pas casser le streak avant minuit)
    cursor = today if today in dates else (today - timedelta(days=1))
    if cursor not in dates:
        return 0

    streak = 0
    while cursor in dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak
    
def get_stats(deck_id=None) -> dict:
    import sys
    pid = getattr(sys.modules[__name__], "_active_profile_id", None)
    with get_connection() as conn:
        if deck_id:
            dc = "AND deck_id=?"
            dp = [deck_id]
        elif pid:
            dc = "AND deck_id IN (SELECT id FROM decks WHERE profile_id=?)"
            dp = [pid]
        else:
            dc = ""
            dp = []

        total = conn.execute(f"SELECT COUNT(*) FROM words WHERE 1=1 {dc}", dp).fetchone()[0]
        due_today = conn.execute(f"SELECT COUNT(*) FROM words WHERE date_prochaine_revision <= datetime('now') {dc}", dp).fetchone()[0]
        focus_cnt = conn.execute(f"SELECT COUNT(*) FROM words WHERE focus=1 {dc}", dp).fetchone()[0]
        
        by_level = conn.execute(f"SELECT niveau_maitrise, COUNT(*) c FROM words WHERE 1=1 {dc} GROUP BY niveau_maitrise ORDER BY niveau_maitrise", dp).fetchall()
        by_famille = conn.execute(f"SELECT famille, COUNT(*) c FROM words WHERE 1=1 {dc} GROUP BY famille ORDER BY c DESC LIMIT 10", dp).fetchall()
        
        by_deck = []
        decks_info = []
        if pid:
            by_deck = conn.execute("SELECT d.name, COUNT(w.id) c FROM decks d LEFT JOIN words w ON w.deck_id = d.id WHERE d.profile_id=? GROUP BY d.id ORDER BY c DESC", (pid,)).fetchall()
            decks_info = conn.execute("SELECT id, name FROM decks WHERE profile_id=? ORDER BY name", (pid,)).fetchall()

        if pid:
            sessions = conn.execute("SELECT * FROM sessions WHERE (profile_id=? OR profile_id IS NULL) AND status IN ('finished','paused') ORDER BY date_debut DESC LIMIT 100", (pid,)).fetchall()
        else:
            sessions = conn.execute("SELECT * FROM sessions WHERE status IN ('finished','paused') ORDER BY date_debut DESC LIMIT 100").fetchall()
        
    return {
        "total": total, "due_today": due_today, "focus_count": focus_cnt,
        "by_level": [(r["niveau_maitrise"], r["c"]) for r in by_level],
        "by_famille": [(r["famille"], r["c"]) for r in by_famille],
        "by_deck": [(r["name"], r["c"]) for r in by_deck],
        "decks_info": [(r["id"], r["name"]) for r in decks_info],
        "sessions": [dict(r) for r in sessions],
    }

def get_deck_charts(deck_id: int) -> dict:
    """Récupère uniquement les données graphiques (SRS et Familles) d'un deck spécifique."""
    with get_connection() as conn:
        by_level = conn.execute("SELECT niveau_maitrise, COUNT(*) c FROM words WHERE deck_id=? GROUP BY niveau_maitrise ORDER BY niveau_maitrise", (deck_id,)).fetchall()
        by_famille = conn.execute("SELECT famille, COUNT(*) c FROM words WHERE deck_id=? GROUP BY famille ORDER BY c DESC LIMIT 10", (deck_id,)).fetchall()
    return {
        "by_level": [(r["niveau_maitrise"], r["c"]) for r in by_level],
        "by_famille": [(r["famille"], r["c"]) for r in by_famille]
    }

# ═══ Import CSV/Excel ══════════════════════════════════════
_COL_ALIASES = {
    "kana":["kana","hiragana","katakana"],"kanji":["kanji"],
    "romaji":["romaji","romanji","roman","rōmaji"],
    "traduction":["traduction","translation","français","francais","meaning","fr"],
    "famille":["famille","type","category","catégorie","categorie"],
    "sens_exemple":["sens","exemple","example","note","notes"],
}
def _map_headers(headers):
    low=[h.lower().strip() for h in headers]; mapping={}
    for field, aliases in _COL_ALIASES.items():
        for alias in aliases:
            for i,h in enumerate(low):
                if alias in h: mapping[field]=headers[i]; break
            if field in mapping: break
    return mapping

def import_from_csv(filepath, deck_id=None):
    did=deck_id or _active_deck_id; added=skipped=0; errors=[]
    try:
        encoding="utf-8"
        for enc in ("utf-8-sig","utf-8","latin-1","cp1252"):
            try: open(filepath,"r",encoding=enc).read(512); encoding=enc; break
            except UnicodeDecodeError: continue
        with open(filepath,"r",encoding=encoding) as f:
            reader=csv.DictReader(f)
            if not reader.fieldnames: return 0,0,["CSV vide."]
            col=_map_headers(list(reader.fieldnames))
            if "kana" not in col or "traduction" not in col: return 0,0,[f"Colonnes introuvables: {', '.join(reader.fieldnames)}"]
            with get_connection() as conn:
                for row in reader:
                    kana=row.get(col["kana"],"").strip(); trad=row.get(col.get("traduction",""),"").strip()
                    if not kana or not trad: skipped+=1; continue
                    existing = conn.execute("SELECT id FROM words WHERE deck_id=? AND kana=? AND traduction=?", (did, kana, trad)).fetchone()
                    if existing:
                        skipped += 1
                        continue
                    conn.execute("INSERT INTO words(deck_id,kana,kanji,romaji,traduction,famille,sens_exemple) VALUES(?,?,?,?,?,?,?)",
                        (did,kana,row.get(col.get("kanji",""),"").strip(),row.get(col.get("romaji",""),"").strip(),trad,row.get(col.get("famille",""),"Autre").strip() or "Autre",row.get(col.get("sens_exemple",""),"").strip()))
                    added+=1
    except Exception as e: errors.append(str(e))
    return added,skipped,errors

def import_from_excel(filepath, deck_id=None):
    did=deck_id or _active_deck_id
    try: import openpyxl
    except ImportError: return 0,0,["openpyxl non installé."]
    try:
        wb=openpyxl.load_workbook(filepath,read_only=True,data_only=True); rows=list(wb.active.iter_rows(values_only=True))
        if not rows: return 0,0,["Feuille vide."]
        headers=[str(h).strip() if h else "" for h in rows[0]]; col=_map_headers(headers)
        if "kana" not in col or "traduction" not in col: return 0,0,[f"Colonnes introuvables: {', '.join(headers)}"]
        col_idx={f:headers.index(h) for f,h in col.items() if h in headers}; added=skipped=0; errors=[]
        with get_connection() as conn:
            for row in rows[1:]:
                def cell(f):
                    i=col_idx.get(f); return str(row[i]).strip() if i is not None and row[i] is not None else ""
                kana=cell("kana"); trad=cell("traduction")
                if not kana or not trad: skipped+=1; continue
                existing = conn.execute("SELECT id FROM words WHERE deck_id=? AND kana=? AND traduction=?", (did, kana, trad)).fetchone()
                if existing:
                    skipped += 1
                    continue
                conn.execute("INSERT INTO words(deck_id,kana,kanji,romaji,traduction,famille,sens_exemple) VALUES(?,?,?,?,?,?,?)",
                    (did,kana,cell("kanji"),cell("romaji"),trad,cell("famille") or "Autre",cell("sens_exemple")))
                added+=1
        return added,skipped,errors
    except Exception as e: return 0,0,[str(e)]

# ═══ Grammar ═══════════════════════════════════════════════
def get_grammar_progress(profile_id=None):
    pid=profile_id or _active_profile_id
    if not pid: return {}
    with get_connection() as c:
        return {r["lesson_id"]:{"completed":r["completed"],"score":r["score"]} for r in c.execute("SELECT lesson_id,completed,score FROM grammar_progress WHERE profile_id=?",(pid,)).fetchall()}
def set_grammar_progress(lesson_id, completed=1, score=0, profile_id=None):
    pid=profile_id or _active_profile_id
    if not pid: return
    with get_connection() as c:
        c.execute("INSERT INTO grammar_progress(profile_id,lesson_id,completed,score) VALUES(?,?,?,?) ON CONFLICT(profile_id,lesson_id) DO UPDATE SET completed=?,score=?",(pid,lesson_id,completed,score,completed,score))

# ═══ Library Decks ═════════════════════════════════════════

LIBRARY_DECKS = lib_deck.LIBRARY_DECKS

def install_library_deck(deck_key, profile_id=None):
    pid = profile_id or _active_profile_id
    if deck_key not in LIBRARY_DECKS: return None, 0
    
    with get_connection() as c:
        existing = c.execute("SELECT id FROM decks WHERE profile_id=? AND name=?", (pid, deck_key)).fetchone()
        if existing:
            return -1, 0 
            
    did = create_deck(deck_key, "Deck pré-installé Gaku", pid, is_library=1)
    added = 0
    with get_connection() as c:
        for kana, kanji, romaji, trad, fam, sens in LIBRARY_DECKS[deck_key]:
            c.execute("INSERT INTO words(deck_id,kana,kanji,romaji,traduction,famille,sens_exemple) VALUES(?,?,?,?,?,?,?)",
                      (did, kana, kanji, romaji, trad, fam, sens))
            added += 1
    return did, added


def install_library_deck(deck_key, profile_id=None):
    pid = profile_id or _active_profile_id
    if deck_key not in LIBRARY_DECKS: return None, 0
    
    with get_connection() as c:
        existing = c.execute("SELECT id FROM decks WHERE profile_id=? AND name=?", (pid, deck_key)).fetchone()
        if existing:
            return -1, 0 
            
    did = create_deck(deck_key, "Deck pré-installé Gaku", pid, is_library=1)
    added = 0
    with get_connection() as c:
        for kana, kanji, romaji, trad, fam, sens in LIBRARY_DECKS[deck_key]:
            c.execute("INSERT INTO words(deck_id,kana,kanji,romaji,traduction,famille,sens_exemple) VALUES(?,?,?,?,?,?,?)",
                      (did, kana, kanji, romaji, trad, fam, sens))
            added += 1
    return did, added

def migrate_orphan_words(profile_id):
    with get_connection() as c:
        orphans=c.execute("SELECT COUNT(*) FROM words WHERE deck_id IS NULL").fetchone()[0]
        if orphans>0:
            did=create_deck("Mes Cartes (V2)","Import auto depuis V2",profile_id)
            c.execute("UPDATE words SET deck_id=? WHERE deck_id IS NULL",(did,)); return did,orphans
    return None,0
