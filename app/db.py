import json
import re
import sqlite3
from datetime import datetime, timezone, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "cards.db"
TPE = timezone(timedelta(hours=8))

_COLUMNS = [
    "slug", "eng_name", "zh_name", "title", "org", "slogan", "skills",
    "avatar_path", "threads", "instagram", "youtube", "linkedin", "website", "email",
    "line_url", "phone", "style", "lang_primary", "created_at",
]


def _norm_skills(raw):
    out = []
    for s in raw or []:
        if isinstance(s, dict):
            name = (s.get("name") or "").strip()
            desc = (s.get("desc") or "").strip()
        else:
            name = str(s).strip()
            desc = ""
        if name:
            out.append({"name": name, "desc": desc})
    return out


def _connect(path=None):
    conn = sqlite3.connect(str(path or DB_PATH), timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=10000")
    except sqlite3.OperationalError:
        pass
    return conn


def init_db(path=None):
    (path or DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = _connect(path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                eng_name TEXT,
                zh_name TEXT,
                title TEXT,
                org TEXT,
                slogan TEXT,
                skills TEXT,
                avatar_path TEXT,
                threads TEXT,
                instagram TEXT,
                youtube TEXT,
                linkedin TEXT,
                website TEXT,
                email TEXT,
                line_url TEXT,
                phone TEXT,
                style TEXT NOT NULL DEFAULT 'clay',
                lang_primary TEXT NOT NULL DEFAULT 'en',
                created_at TEXT
            )
            """
        )
        try:
            conn.execute("ALTER TABLE cards ADD COLUMN lang_primary TEXT NOT NULL DEFAULT 'en'")
        except sqlite3.OperationalError:
            pass
        try:
            conn.execute("ALTER TABLE cards ADD COLUMN youtube TEXT")
        except sqlite3.OperationalError:
            pass
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS invites (
                token TEXT PRIMARY KEY,
                created_at TEXT,
                expires_at REAL,
                uses INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        try:
            conn.execute("ALTER TABLE invites ADD COLUMN uses INTEGER NOT NULL DEFAULT 0")
        except sqlite3.OperationalError:
            pass
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS otps (
                login_id TEXT PRIMARY KEY,
                code_hash TEXT NOT NULL,
                expires_at REAL NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0,
                created_at TEXT
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


RESERVED_SLUGS = {
    "", "ui", "make", "made", "login", "verify", "logout", "admin",
    "edit", "delete", "invite", "preview", "static", "demo",
}


def _slugify(eng_name, zh_name):
    base = re.sub(r"[^a-z0-9]+", "-", (eng_name or "").lower()).strip("-")
    zh = re.sub(r"[^0-9A-Za-z一-鿿]+", "", (zh_name or ""))
    slug = f"{base}-{zh}" if (base and zh) else (base or zh or "card")
    slug = slug.strip("-")[:80] or "card"
    if slug in RESERVED_SLUGS:
        slug = f"{slug}-card"
    return slug


def slug_exists(slug, path=None):
    conn = _connect(path)
    try:
        row = conn.execute("SELECT 1 FROM cards WHERE slug = ?", (slug,)).fetchone()
        return row is not None
    finally:
        conn.close()


def _unique_slug(base, path=None):
    slug = base
    n = 2
    while slug_exists(slug, path):
        slug = f"{base}-{n}"
        n += 1
    return slug


def insert_card(data, path=None):
    slug = _unique_slug(_slugify(data.get("eng_name"), data.get("zh_name")), path)
    skills = data.get("skills") or []
    if not isinstance(skills, str):
        skills = json.dumps(skills, ensure_ascii=False)
    row = {
        "slug": slug,
        "eng_name": data.get("eng_name") or "",
        "zh_name": data.get("zh_name") or "",
        "title": data.get("title") or "",
        "org": data.get("org") or "",
        "slogan": data.get("slogan") or "",
        "skills": skills,
        "avatar_path": data.get("avatar_path"),
        "threads": data.get("threads") or "",
        "instagram": data.get("instagram") or "",
        "youtube": data.get("youtube") or "",
        "linkedin": data.get("linkedin") or "",
        "website": data.get("website") or "",
        "email": data.get("email") or "",
        "line_url": data.get("line_url") or "",
        "phone": data.get("phone") or "",
        "style": data.get("style") or "clay",
        "lang_primary": data.get("lang_primary") or "en",
        "created_at": datetime.now(TPE).isoformat(),
    }
    conn = _connect(path)
    try:
        conn.execute(
            f"INSERT INTO cards ({', '.join(_COLUMNS)}) "
            f"VALUES ({', '.join(':' + c for c in _COLUMNS)})",
            row,
        )
        conn.commit()
    finally:
        conn.close()
    return slug


def get_card(slug, path=None):
    conn = _connect(path)
    try:
        row = conn.execute("SELECT * FROM cards WHERE slug = ?", (slug,)).fetchone()
    finally:
        conn.close()
    if row is None:
        return None
    card = dict(row)
    try:
        card["skills"] = _norm_skills(json.loads(card["skills"]) if card["skills"] else [])
    except (ValueError, TypeError):
        card["skills"] = []
    return card


def list_cards(path=None):
    conn = _connect(path)
    try:
        rows = conn.execute("SELECT * FROM cards ORDER BY id DESC").fetchall()
    finally:
        conn.close()
    cards = []
    for row in rows:
        c = dict(row)
        try:
            c["skills"] = _norm_skills(json.loads(c["skills"]) if c["skills"] else [])
        except (ValueError, TypeError):
            c["skills"] = []
        cards.append(c)
    return cards


_EDITABLE = [
    "eng_name", "zh_name", "title", "org", "slogan", "skills", "avatar_path",
    "threads", "instagram", "youtube", "linkedin", "website", "email", "line_url", "phone", "style", "lang_primary",
]


def update_card(slug, data, path=None):
    sets = []
    values = {}
    for col in _EDITABLE:
        if col not in data:
            continue
        val = data[col]
        if col == "skills" and not isinstance(val, str):
            val = json.dumps(val or [], ensure_ascii=False)
        sets.append(f"{col} = :{col}")
        values[col] = val
    if not sets:
        return False
    values["slug"] = slug
    conn = _connect(path)
    try:
        cur = conn.execute(f"UPDATE cards SET {', '.join(sets)} WHERE slug = :slug", values)
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_card(slug, path=None):
    conn = _connect(path)
    try:
        cur = conn.execute("DELETE FROM cards WHERE slug = ?", (slug,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def create_invite(ttl_seconds=1800, path=None):
    import secrets
    import time
    token = secrets.token_urlsafe(16)
    now = time.time()
    conn = _connect(path)
    try:
        conn.execute("DELETE FROM invites WHERE expires_at < ?", (now,))
        conn.execute(
            "INSERT INTO invites (token, created_at, expires_at, uses) VALUES (?, ?, ?, 0)",
            (token, datetime.now(TPE).isoformat(), now + ttl_seconds),
        )
        conn.commit()
    finally:
        conn.close()
    return token


def get_invite(token, path=None):
    import time
    conn = _connect(path)
    try:
        row = conn.execute("SELECT * FROM invites WHERE token = ?", (token,)).fetchone()
    finally:
        conn.close()
    if row is None:
        return None
    inv = dict(row)
    if time.time() > (inv.get("expires_at") or 0):
        return None
    return inv


def bump_invite(token, path=None):
    conn = _connect(path)
    try:
        conn.execute("UPDATE invites SET uses = uses + 1 WHERE token = ?", (token,))
        conn.commit()
    finally:
        conn.close()


def create_otp(login_id, code_hash, expires_at, path=None):
    conn = _connect(path)
    try:
        conn.execute("DELETE FROM otps WHERE expires_at < ?", (expires_at - 3600,))
        conn.execute(
            "INSERT OR REPLACE INTO otps (login_id, code_hash, expires_at, attempts, created_at) "
            "VALUES (?, ?, ?, 0, ?)",
            (login_id, code_hash, expires_at, datetime.now(TPE).isoformat()),
        )
        conn.commit()
    finally:
        conn.close()


def get_otp(login_id, path=None):
    conn = _connect(path)
    try:
        row = conn.execute("SELECT * FROM otps WHERE login_id = ?", (login_id,)).fetchone()
    finally:
        conn.close()
    return dict(row) if row else None


def bump_otp_attempts(login_id, path=None):
    conn = _connect(path)
    try:
        conn.execute("UPDATE otps SET attempts = attempts + 1 WHERE login_id = ?", (login_id,))
        conn.commit()
    finally:
        conn.close()


def delete_otp(login_id, path=None):
    conn = _connect(path)
    try:
        conn.execute("DELETE FROM otps WHERE login_id = ?", (login_id,))
        conn.commit()
    finally:
        conn.close()
