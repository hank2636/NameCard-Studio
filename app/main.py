import hashlib
import hmac
import io
import os
import re
import secrets
import sys
import time
from pathlib import Path
from urllib.parse import quote, urlparse

from fastapi import FastAPI, Request, UploadFile, Form, File
from fastapi.responses import RedirectResponse, HTMLResponse, PlainTextResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from starlette.concurrency import run_in_threadpool
from PIL import Image

from . import db
from . import og
from .mailer import send_otp
from .styles import style_list, template_of, DEFAULT_STYLE, STYLES

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env():
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


_load_env()


def _secret_key():
    env_key = os.environ.get("SECRET_KEY")
    if env_key:
        if len(env_key) >= 16:
            return env_key
        print(
            '[WARN] SECRET_KEY 太短（<16 字），已忽略並改用自動產生的金鑰。'
            ' 請設一把夠長的：python3 -c "import secrets; print(secrets.token_hex(32))"',
            file=sys.stderr, flush=True,
        )
    key_file = BASE_DIR / "data" / "secret.key"
    if key_file.exists():
        return key_file.read_text(encoding="utf-8").strip()
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key = secrets.token_hex(32)
    key_file.write_text(key, encoding="utf-8")
    try:
        os.chmod(key_file, 0o600)
    except OSError:
        pass
    return key


SECRET_KEY = _secret_key()
OWNER_EMAIL = os.environ.get("OWNER_EMAIL", "owner@example.com")
PUBLIC_BASE = os.environ.get("PUBLIC_BASE", "http://localhost:18854")
PORT = int(os.environ.get("PORT", "18854"))
HOME_SLUG = os.environ.get("HOME_SLUG", "")


def _norm_admin_prefix(v):
    v = re.sub(r"[^A-Za-z0-9_-]", "", (v or "").strip().strip("/"))
    return "/" + v if v else ""


ADMIN = _norm_admin_prefix(os.environ.get("ADMIN_PREFIX", ""))

OTP_TTL = 600
OTP_COOLDOWN = 60
OTP_MAX_ATTEMPTS = 5
ALLOWED_AVATAR_EXT = {"jpg", "jpeg", "png", "webp"}
MAX_AVATAR_BYTES = 5 * 1024 * 1024

MAX_LEN = {
    "eng_name": 80, "zh_name": 80, "title": 120, "org": 120, "slogan": 300,
    "threads": 400, "instagram": 400, "youtube": 400, "linkedin": 400,
    "website": 400, "email": 254, "line_url": 400, "phone": 40,
    "skill_name": 60, "skill_desc": 500,
}
MAX_SKILLS = 30
MAX_INVITE_USES = 25
MAX_IMAGE_PIXELS = 24_000_000

HTTPS_ONLY = PUBLIC_BASE.lower().startswith("https")
_PUBLIC_HOST = (urlparse(PUBLIC_BASE).hostname or "").lower()
IS_LOCAL = _PUBLIC_HOST in ("", "localhost", "127.0.0.1", "0.0.0.0")
ALLOWED_ORIGIN_HOSTS = {_PUBLIC_HOST, "localhost", "127.0.0.1"}

_last_otp_global = 0.0


def _otp_hash(code):
    return hmac.new(SECRET_KEY.encode(), (code or "").encode(), hashlib.sha256).hexdigest()

app = FastAPI()
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    https_only=HTTPS_ONLY,
    same_site="strict",
    max_age=8 * 3600,
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        origin = request.headers.get("origin")
        if origin:
            oh = (urlparse(origin).hostname or "").lower()
            if oh not in ALLOWED_ORIGIN_HOSTS:
                return PlainTextResponse("bad origin", status_code=403)
    resp = await call_next(request)
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    resp.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; "
        "img-src 'self' data:; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "script-src 'self' 'unsafe-inline'; "
        "connect-src 'self'; "
        "base-uri 'self'; object-src 'none'; frame-ancestors 'self'; form-action 'self'",
    )
    if HTTPS_ONLY:
        resp.headers.setdefault(
            "Strict-Transport-Security", "max-age=63072000; includeSubDomains"
        )
    return resp


app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

db.init_db()


def _clip(s, n):
    return (s or "").strip()[:n]


def _safe_url(u, limit=400):
    u = (u or "").strip()[:limit]
    if not u:
        return ""
    head = u.split("/", 1)[0]
    if ":" in head and not u.lower().startswith(("http://", "https://")):
        return ""
    return u


def _render_href(u):
    u = (u or "").strip()
    if not u:
        return ""
    head = u.split("/", 1)[0]
    if ":" in head and not u.lower().startswith(("http://", "https://", "mailto:", "tel:")):
        return "#"
    return u


def _safe_email(e):
    e = (e or "").strip()[:254]
    if not e:
        return ""
    if re.search(r"[\s<>,;]", e) or e.count("@") != 1:
        return ""
    return e


def _handle_from_url(url):
    if not url:
        return ""
    m = re.search(r"@([A-Za-z0-9_.]+)", url)
    if m:
        return "@" + m.group(1)
    m = re.search(r"(?:instagram\.com|threads\.net|threads\.com)/([A-Za-z0-9_.]+)", url)
    if m:
        return "@" + m.group(1)
    return ""


def _web_label(url):
    if not url:
        return ""
    s = re.sub(r"^https?://", "", url)
    s = re.sub(r"^www\.", "", s)
    return s.rstrip("/")


def build_links(card):
    links = []
    if card.get("threads"):
        links.append({"key": "threads", "label": "Threads", "href": _render_href(card["threads"]),
                      "sub": _handle_from_url(card["threads"]), "blank": True})
    if card.get("instagram"):
        links.append({"key": "instagram", "label": "Instagram", "href": _render_href(card["instagram"]),
                      "sub": _handle_from_url(card["instagram"]), "blank": True})
    if card.get("youtube"):
        links.append({"key": "youtube", "label": "YouTube", "href": _render_href(card["youtube"]),
                      "sub": "", "blank": True})
    if card.get("email"):
        em = _safe_email(card["email"])
        if em:
            links.append({"key": "email", "label": "Email", "href": "mailto:" + em,
                          "sub": em, "blank": False})
    if card.get("line_url"):
        links.append({"key": "line", "label": "LINE", "href": _render_href(card["line_url"]),
                      "sub": "", "blank": True})
    if card.get("website"):
        links.append({"key": "web", "label": "官方網站", "href": _render_href(card["website"]),
                      "sub": _web_label(card["website"]), "blank": True})
    if card.get("linkedin"):
        links.append({"key": "linkedin", "label": "LinkedIn", "href": _render_href(card["linkedin"]),
                      "sub": card.get("zh_name", ""), "blank": True})
    return links


def _render_card(request, card, is_demo):
    lang_primary = card.get("lang_primary") or "en"
    eng = card.get("eng_name", "")
    zh = card.get("zh_name", "")
    primary_name, secondary_name = (zh, eng) if lang_primary == "zh" else (eng, zh)
    ctx = {
        "eng_name": eng,
        "zh_name": zh,
        "lang_primary": lang_primary,
        "primary_name": primary_name,
        "secondary_name": secondary_name,
        "title": card.get("title", ""),
        "org": card.get("org", ""),
        "slogan": card.get("slogan", ""),
        "skills": db._norm_skills(card.get("skills")),
        "avatar_url": card.get("avatar_path") or None,
        "email": card.get("email", ""),
        "phone": card.get("phone", ""),
        "website": card.get("website", ""),
    }
    style = card.get("style", DEFAULT_STYLE)
    if is_demo:
        og_slug = "_demo-" + style
        og_url = PUBLIC_BASE + "/preview?style=" + quote(style)
    else:
        og_slug = card.get("slug", "")
        og_url = PUBLIC_BASE + "/" + quote(og_slug)
    og_desc_parts = [p for p in [card.get("title", ""), card.get("org", "")] if p]
    og_ctx = {
        "og_title": " ".join(p for p in [card.get("eng_name", ""), card.get("zh_name", "")] if p) or "數位名片",
        "og_desc": " · ".join(og_desc_parts) or card.get("slogan", ""),
        "og_image": PUBLIC_BASE + og.image_path(og_slug),
        "og_url": og_url,
    }
    return templates.TemplateResponse(
        request,
        template_of(style),
        {"card": ctx, "links": build_links(card), "is_demo": is_demo, **og_ctx},
    )


DEMO_CARD = {
    "eng_name": "Yuki", "zh_name": "林悠希", "title": "視覺設計師",
    "org": "現職 自由接案", "slogan": "把喜歡的東西，做成別人也喜歡的樣子。",
    "skills": [
        {"name": "平面設計", "desc": "海報、包裝、社群主視覺，從概念到完稿。擅長把品牌調性收進一張畫面裡。"},
        {"name": "插畫", "desc": "角色與情境插畫，水彩與數位皆可，常用於品牌故事與產品包裝。"},
        {"name": "品牌視覺", "desc": "從 logo、配色到應用規範，建立一致又好用的品牌識別系統。"},
        {"name": "社群經營"},
    ],
    "threads": "https://www.threads.net/@yuki.demo",
    "instagram": "https://www.instagram.com/yuki.demo",
    "youtube": "https://www.youtube.com/@yuki.demo",
    "linkedin": "https://www.linkedin.com/in/yuki-demo",
    "website": "https://yuki.example.com",
    "email": "hello@example.com",
    "line_url": "https://line.me/ti/p/~demo",
    "phone": "+886900000000",
    "avatar_path": "/static/demo-avatar.jpg", "style": "clay", "lang_primary": "en",
}


def _ensure_demo_og():
    for s in style_list():
        card = dict(DEMO_CARD)
        card["style"] = s["id"]
        og.generate(card, "_demo-" + s["id"])


_ensure_demo_og()


@app.get("/")
def root():
    if HOME_SLUG and db.get_card(HOME_SLUG):
        return RedirectResponse("/" + quote(HOME_SLUG))
    return RedirectResponse("/ui")


@app.get("/ui")
def ui(request: Request):
    return templates.TemplateResponse(
        request, "ui.html",
        {"styles": style_list(), "default_style": DEFAULT_STYLE},
    )


@app.get("/preview")
def preview(request: Request, style: str = "clay", lang: str = "en"):
    card = dict(DEMO_CARD)
    card["style"] = style
    card["lang_primary"] = "zh" if lang == "zh" else "en"
    return _render_card(request, card, is_demo=True)


@app.get(ADMIN + "/make")
def make_get(request: Request):
    if request.session.get("authed") is not True:
        return RedirectResponse(ADMIN + "/login")
    return templates.TemplateResponse(
        request, "make.html",
        {"styles": style_list(), "default_style": DEFAULT_STYLE,
         "mode": "create", "action": ADMIN + "/make", "card": None, "admin": ADMIN},
    )


@app.post(ADMIN + "/make")
async def make_post(
    request: Request,
    eng_name: str = Form(...),
    zh_name: str = Form(...),
    title: str = Form(""),
    org: str = Form(""),
    slogan: str = Form(""),
    skill_name: list[str] = Form([]),
    skill_desc: list[str] = Form([]),
    avatar: UploadFile = File(None),
    threads: str = Form(""),
    instagram: str = Form(""),
    youtube: str = Form(""),
    linkedin: str = Form(""),
    website: str = Form(""),
    email: str = Form(""),
    line_url: str = Form(""),
    phone: str = Form(""),
    style: str = Form("clay"),
    lang_primary: str = Form("en"),
):
    if request.session.get("authed") is not True:
        return RedirectResponse(ADMIN + "/login", status_code=303)

    data = _build_data(eng_name, zh_name, title, org, slogan,
                       _skills_from_form(skill_name, skill_desc),
                       threads, instagram, youtube, linkedin, website, email,
                       line_url, phone, style, lang_primary)
    slug = db._unique_slug(db._slugify(data["eng_name"], data["zh_name"]))
    avatar_path, err = await _save_avatar(avatar, slug)
    if err:
        return err
    if avatar_path:
        data["avatar_path"] = avatar_path
    slug = db.insert_card(data)
    await run_in_threadpool(og.generate, db.get_card(slug), slug)
    return RedirectResponse("/" + quote(slug), status_code=303)


@app.get("/made")
def made(request: Request, slug: str = ""):
    if not slug or db.get_card(slug) is None:
        return RedirectResponse("/ui")
    return templates.TemplateResponse(
        request, "made.html",
        {"slug": slug, "url": PUBLIC_BASE + "/" + quote(slug), "admin": ADMIN},
    )


@app.get(ADMIN + "/login")
def login_get(request: Request):
    return templates.TemplateResponse(request, "login.html", {"error": "", "admin": ADMIN})


@app.post(ADMIN + "/login")
def login_post(request: Request):
    global _last_otp_global
    now = time.time()
    mail_configured = bool(os.environ.get("GMAIL_USER") and os.environ.get("GMAIL_APP_PASSWORD"))
    if not mail_configured and not IS_LOCAL:
        return templates.TemplateResponse(
            request, "login.html",
            {"error": "伺服器尚未設定寄信功能，暫時無法登入", "admin": ADMIN},
        )
    if now - _last_otp_global < OTP_COOLDOWN:
        return templates.TemplateResponse(
            request, "login.html",
            {"error": "寄送太頻繁，請稍後再試", "admin": ADMIN},
        )
    code = f"{secrets.randbelow(1000000):06d}"
    login_id = secrets.token_urlsafe(16)
    db.create_otp(login_id, _otp_hash(code), now + OTP_TTL)
    request.session.clear()
    request.session["login_id"] = login_id
    _last_otp_global = now
    send_otp(OWNER_EMAIL, code)
    return RedirectResponse(ADMIN + "/verify", status_code=303)


@app.get(ADMIN + "/verify")
def verify_get(request: Request):
    return templates.TemplateResponse(request, "verify.html", {"error": "", "admin": ADMIN})


@app.post(ADMIN + "/verify")
def verify_post(request: Request, code: str = Form("")):
    login_id = request.session.get("login_id")
    rec = db.get_otp(login_id) if login_id else None
    now = time.time()
    if not rec or now > rec["expires_at"] or rec["attempts"] >= OTP_MAX_ATTEMPTS:
        if login_id:
            db.delete_otp(login_id)
        request.session.pop("login_id", None)
        return templates.TemplateResponse(
            request, "verify.html",
            {"error": "驗證碼錯誤或已過期，請重新寄送登入碼", "admin": ADMIN},
        )
    if secrets.compare_digest(_otp_hash(code.strip()), rec["code_hash"]):
        db.delete_otp(login_id)
        request.session.clear()
        request.session["authed"] = True
        return RedirectResponse(ADMIN + "/make", status_code=303)
    db.bump_otp_attempts(login_id)
    return templates.TemplateResponse(
        request, "verify.html",
        {"error": "驗證碼錯誤或已過期", "admin": ADMIN},
    )


@app.get(ADMIN + "/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/ui", status_code=303)


async def _save_avatar(avatar, slug):
    if avatar is None or not avatar.filename:
        return None, None
    ext = avatar.filename.rsplit(".", 1)[-1].lower() if "." in avatar.filename else ""
    if ext not in ALLOWED_AVATAR_EXT:
        return None, PlainTextResponse("頭像格式僅支援 jpg / jpeg / png / webp", status_code=400)
    if getattr(avatar, "size", None) and avatar.size > MAX_AVATAR_BYTES:
        return None, PlainTextResponse("頭像檔案不可超過 5MB", status_code=400)
    content = await avatar.read()
    if len(content) > MAX_AVATAR_BYTES:
        return None, PlainTextResponse("頭像檔案不可超過 5MB", status_code=400)
    try:
        with Image.open(io.BytesIO(content)) as im:
            im.verify()
        with Image.open(io.BytesIO(content)) as im2:
            w, h = im2.size
        if w * h > MAX_IMAGE_PIXELS:
            return None, PlainTextResponse("頭像圖片尺寸過大", status_code=400)
    except Exception:
        return None, PlainTextResponse("頭像必須是有效的圖片檔", status_code=400)
    avatar_dir = BASE_DIR / "static" / "avatars"
    avatar_dir.mkdir(parents=True, exist_ok=True)
    dest = (avatar_dir / f"{slug}.{ext}").resolve()
    if not dest.is_relative_to(avatar_dir.resolve()):
        return None, PlainTextResponse("無效的檔名", status_code=400)
    dest.write_bytes(content)
    return f"/static/avatars/{slug}.{ext}", None


def _skills_from_form(names, descs):
    names = names or []
    descs = descs or []
    out = []
    for i, name in enumerate(names):
        name = _clip(name, MAX_LEN["skill_name"])
        if not name:
            continue
        desc = _clip(descs[i] if i < len(descs) else "", MAX_LEN["skill_desc"])
        out.append({"name": name, "desc": desc})
        if len(out) >= MAX_SKILLS:
            break
    return out


def _build_data(eng_name, zh_name, title, org, slogan, skills,
                threads, instagram, youtube, linkedin, website, email, line_url, phone, style,
                lang_primary="en"):
    style = (style or "").strip()
    return {
        "eng_name": _clip(eng_name, MAX_LEN["eng_name"]),
        "zh_name": _clip(zh_name, MAX_LEN["zh_name"]),
        "title": _clip(title, MAX_LEN["title"]),
        "org": _clip(org, MAX_LEN["org"]),
        "slogan": _clip(slogan, MAX_LEN["slogan"]),
        "skills": skills,
        "threads": _safe_url(threads, MAX_LEN["threads"]),
        "instagram": _safe_url(instagram, MAX_LEN["instagram"]),
        "youtube": _safe_url(youtube, MAX_LEN["youtube"]),
        "linkedin": _safe_url(linkedin, MAX_LEN["linkedin"]),
        "website": _safe_url(website, MAX_LEN["website"]),
        "email": _safe_email(email),
        "line_url": _safe_url(line_url, MAX_LEN["line_url"]),
        "phone": _clip(phone, MAX_LEN["phone"]),
        "style": style if style in STYLES else "clay",
        "lang_primary": "zh" if lang_primary == "zh" else "en",
    }


@app.get(ADMIN + "/edit/{slug}")
def edit_get(request: Request, slug: str):
    if request.session.get("authed") is not True:
        return RedirectResponse(ADMIN + "/login")
    card = db.get_card(slug)
    if card is None:
        return PlainTextResponse("找不到這張名片", status_code=404)
    return templates.TemplateResponse(
        request, "make.html",
        {"styles": style_list(), "default_style": card.get("style", "clay"),
         "mode": "edit", "action": ADMIN + "/edit/" + quote(slug), "card": card, "admin": ADMIN},
    )


@app.post(ADMIN + "/edit/{slug}")
async def edit_post(request: Request, slug: str,
                    eng_name: str = Form(...), zh_name: str = Form(...),
                    title: str = Form(""), org: str = Form(""), slogan: str = Form(""),
                    skill_name: list[str] = Form([]), skill_desc: list[str] = Form([]),
                    avatar: UploadFile = File(None),
                    threads: str = Form(""), instagram: str = Form(""), youtube: str = Form(""),
                    linkedin: str = Form(""),
                    website: str = Form(""), email: str = Form(""), line_url: str = Form(""),
                    phone: str = Form(""), style: str = Form("clay"), lang_primary: str = Form("en")):
    if request.session.get("authed") is not True:
        return RedirectResponse(ADMIN + "/login", status_code=303)
    if db.get_card(slug) is None:
        return PlainTextResponse("找不到這張名片", status_code=404)
    data = _build_data(eng_name, zh_name, title, org, slogan, _skills_from_form(skill_name, skill_desc),
                       threads, instagram, youtube, linkedin, website, email, line_url, phone, style, lang_primary)
    avatar_path, err = await _save_avatar(avatar, slug)
    if err:
        return err
    if avatar_path:
        data["avatar_path"] = avatar_path
    db.update_card(slug, data)
    await run_in_threadpool(og.generate, db.get_card(slug), slug)
    return RedirectResponse("/" + quote(slug), status_code=303)


@app.get(ADMIN + "/admin")
def admin_get(request: Request):
    if request.session.get("authed") is not True:
        return RedirectResponse(ADMIN + "/login")
    return templates.TemplateResponse(
        request, "admin.html",
        {"cards": db.list_cards(), "public_base": PUBLIC_BASE, "admin": ADMIN},
    )


@app.post(ADMIN + "/delete/{slug}")
def delete_post(request: Request, slug: str):
    if request.session.get("authed") is not True:
        return RedirectResponse(ADMIN + "/login", status_code=303)
    card = db.get_card(slug)
    if card and card.get("avatar_path"):
        try:
            (BASE_DIR / card["avatar_path"].lstrip("/")).unlink(missing_ok=True)
        except OSError:
            pass
    og.remove(slug)
    db.delete_card(slug)
    return RedirectResponse(ADMIN + "/admin", status_code=303)


@app.post(ADMIN + "/invite")
def invite_create(request: Request):
    if request.session.get("authed") is not True:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    token = db.create_invite(1800)
    return JSONResponse({"url": PUBLIC_BASE + "/invite/" + token, "ttl_minutes": 30})


def _invite_valid(token):
    inv = db.get_invite(token)
    return inv is not None and inv.get("uses", 0) < MAX_INVITE_USES


@app.get("/invite/{token}")
def invite_get(request: Request, token: str):
    if not _invite_valid(token):
        return PlainTextResponse("此分享連結已失效（30 分鐘內有效）", status_code=410)
    return templates.TemplateResponse(
        request, "make.html",
        {"styles": style_list(), "default_style": DEFAULT_STYLE,
         "mode": "invite", "action": "/invite/" + token, "card": None, "admin": ""},
    )


@app.post("/invite/{token}")
async def invite_post(request: Request, token: str,
                      eng_name: str = Form(...), zh_name: str = Form(...),
                      title: str = Form(""), org: str = Form(""), slogan: str = Form(""),
                      skill_name: list[str] = Form([]), skill_desc: list[str] = Form([]),
                      avatar: UploadFile = File(None),
                      threads: str = Form(""), instagram: str = Form(""), youtube: str = Form(""),
                      linkedin: str = Form(""),
                      website: str = Form(""), email: str = Form(""), line_url: str = Form(""),
                      phone: str = Form(""), style: str = Form("clay"), lang_primary: str = Form("en")):
    if not _invite_valid(token):
        return PlainTextResponse("此分享連結已失效（30 分鐘內有效）", status_code=410)
    data = _build_data(eng_name, zh_name, title, org, slogan, _skills_from_form(skill_name, skill_desc),
                       threads, instagram, youtube, linkedin, website, email, line_url, phone, style, lang_primary)
    slug = db._unique_slug(db._slugify(data["eng_name"], data["zh_name"]))
    avatar_path, err = await _save_avatar(avatar, slug)
    if err:
        return err
    if avatar_path:
        data["avatar_path"] = avatar_path
    slug = db.insert_card(data)
    db.bump_invite(token)
    await run_in_threadpool(og.generate, db.get_card(slug), slug)
    return RedirectResponse("/" + quote(slug), status_code=303)


@app.get("/{slug}")
def card_page(request: Request, slug: str):
    card = db.get_card(slug)
    if card is None:
        return PlainTextResponse("找不到這張名片", status_code=404)
    return _render_card(request, card, is_demo=False)
