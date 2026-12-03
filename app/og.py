import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = Path(__file__).resolve().parent.parent
OG_DIR = BASE_DIR / "static" / "og"
BRAND_DOMAIN = os.environ.get("BRAND_DOMAIN", "example.com")
CJK_FONT = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
LAT_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

W, H = 1200, 630

PALETTES = {
    "clay": {
        "bg_top": (243, 239, 231), "bg_bot": (222, 215, 202),
        "panel": (246, 241, 233), "ring": (255, 255, 255),
        "txt": (74, 65, 54), "muted": (147, 134, 116), "accent": (199, 154, 58),
        "shadow": (168, 152, 128, 150), "chip": (240, 234, 224), "ph": (237, 231, 220),
    },
    "dark-felt": {
        "bg_top": (26, 26, 32), "bg_bot": (11, 11, 13),
        "panel": (32, 32, 36), "ring": (46, 46, 52),
        "txt": (230, 230, 234), "muted": (140, 140, 148), "accent": (207, 207, 214),
        "shadow": (0, 0, 0, 170), "chip": (23, 23, 26), "ph": (26, 26, 29),
    },
    "sky": {
        "bg_top": (226, 237, 255), "bg_bot": (70, 111, 214),
        "panel": (216, 230, 252), "ring": (237, 244, 255),
        "txt": (36, 51, 85), "muted": (94, 119, 176), "accent": (76, 109, 245),
        "shadow": (40, 76, 162, 170), "chip": (237, 244, 255), "ph": (207, 224, 255),
    },
    "glass": {
        "bg_top": (246, 248, 251), "bg_bot": (224, 228, 234),
        "panel": (248, 250, 253), "ring": (255, 255, 255),
        "txt": (42, 46, 55), "muted": (110, 118, 130), "accent": (106, 116, 232),
        "shadow": (120, 130, 150, 120), "chip": (240, 242, 246), "ph": (238, 240, 244),
    },
    "dusk": {
        "bg_top": (157, 169, 191), "bg_bot": (110, 122, 146),
        "panel": (196, 205, 221), "ring": (223, 229, 240),
        "txt": (42, 49, 64), "muted": (95, 108, 130), "accent": (78, 134, 176),
        "shadow": (68, 80, 104, 150), "chip": (190, 200, 217), "ph": (202, 210, 224),
    },
    "pastel": {
        "bg_top": (247, 232, 246), "bg_bot": (228, 244, 238),
        "panel": (252, 248, 253), "ring": (255, 255, 255),
        "txt": (75, 69, 96), "muted": (134, 126, 156), "accent": (168, 123, 214),
        "shadow": (150, 138, 184, 110), "chip": (246, 240, 250), "ph": (240, 234, 250),
    },
    "liquid": {
        "bg_top": (236, 234, 231), "bg_bot": (202, 200, 197),
        "panel": (20, 20, 25), "ring": (126, 107, 255),
        "txt": (244, 245, 248), "muted": (168, 168, 182), "accent": (180, 155, 255),
        "shadow": (0, 0, 0, 120), "chip": (28, 28, 34), "ph": (28, 28, 34),
    },
    "lumina": {
        "bg_top": (250, 245, 240), "bg_bot": (223, 217, 207),
        "panel": (255, 255, 255), "ring": (135, 98, 248),
        "txt": (38, 36, 44), "muted": (139, 133, 144), "accent": (90, 87, 230),
        "shadow": (120, 108, 150, 90), "chip": (246, 243, 248), "ph": (239, 233, 242),
    },
    "soft": {
        "bg_top": (231, 234, 240), "bg_bot": (231, 234, 240),
        "panel": (231, 234, 240), "ring": (165, 172, 190),
        "txt": (58, 66, 86), "muted": (148, 156, 176), "accent": (110, 122, 153),
        "shadow": (165, 172, 190, 150), "chip": (231, 234, 240), "ph": (231, 234, 240),
    },
    "mist": {
        "bg_top": (46, 58, 52), "bg_bot": (16, 23, 20),
        "panel": (30, 38, 36), "ring": (231, 182, 90),
        "txt": (244, 246, 245), "muted": (176, 184, 180), "accent": (231, 182, 90),
        "shadow": (0, 0, 0, 150), "chip": (38, 46, 44), "ph": (30, 38, 36),
    },
    "igloo": {
        "bg_top": (244, 251, 255), "bg_bot": (203, 227, 244),
        "panel": (234, 244, 251), "ring": (255, 255, 255),
        "txt": (36, 58, 82), "muted": (92, 122, 149), "accent": (46, 134, 201),
        "shadow": (86, 130, 170, 120), "chip": (226, 241, 251), "ph": (218, 236, 248),
    },
    "paper": {
        "bg_top": (143, 159, 151), "bg_bot": (123, 139, 131),
        "panel": (135, 151, 144), "ring": (156, 172, 164),
        "txt": (244, 247, 244), "muted": (210, 220, 214), "accent": (238, 242, 239),
        "shadow": (74, 86, 80, 150), "chip": (131, 147, 140), "ph": (127, 143, 136),
    },
    "abyss": {
        "bg_top": (16, 47, 60), "bg_bot": (4, 37, 47),
        "panel": (16, 32, 46), "ring": (255, 255, 255),
        "txt": (234, 244, 248), "muted": (168, 192, 202), "accent": (159, 227, 240),
        "shadow": (2, 12, 22, 170), "chip": (22, 40, 56), "ph": (18, 36, 50),
    },
    "onyx": {
        "bg_top": (47, 50, 60), "bg_bot": (28, 30, 37),
        "panel": (38, 41, 50), "ring": (72, 76, 88),
        "txt": (236, 238, 243), "muted": (150, 158, 170), "accent": (199, 206, 218),
        "shadow": (6, 8, 14, 175), "chip": (40, 44, 54), "ph": (34, 37, 46),
    },
    "glow": {
        "bg_top": (219, 209, 195), "bg_bot": (182, 169, 154),
        "panel": (236, 229, 219), "ring": (250, 246, 240),
        "txt": (74, 63, 51), "muted": (150, 136, 118), "accent": (150, 130, 104),
        "shadow": (120, 100, 78, 130), "chip": (230, 222, 211), "ph": (224, 216, 204),
    },
}


def _has_cjk(s):
    return any("⺀" <= c <= "鿿" or "　" <= c <= "ヿ" or "＀" <= c <= "￯" for c in (s or ""))


def _font(size, text):
    try:
        return ImageFont.truetype(CJK_FONT if _has_cjk(text) else LAT_FONT, size)
    except OSError:
        return ImageFont.truetype(CJK_FONT, size)


def _gradient(top, bot):
    col = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / (H - 1)
        col.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return col.resize((W, H))


def _text_w(draw, text, font):
    return draw.textbbox((0, 0), text, font=font)[2]


def _wrap(draw, text, font, max_w):
    out, line = [], ""
    for ch in text:
        if _text_w(draw, line + ch, font) <= max_w:
            line += ch
        else:
            out.append(line)
            line = ch
        if len(out) >= 2:
            break
    if line and len(out) < 2:
        out.append(line)
    if len(out) == 2 and _text_w(draw, out[1], font) > max_w:
        while out[1] and _text_w(draw, out[1] + "…", font) > max_w:
            out[1] = out[1][:-1]
        out[1] += "…"
    return out[:2]


def _circle_avatar(path, size):
    img = Image.open(path).convert("RGB")
    sw, sh = img.size
    scale = size / min(sw, sh)
    img = img.resize((int(sw * scale), int(sh * scale)))
    left = (img.width - size) // 2
    top = (img.height - size) // 2
    img = img.crop((left, top, left + size, top + size))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size, size), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def image_path(slug):
    return f"/static/og/{slug}.png"


def remove(slug):
    try:
        p = (OG_DIR / f"{slug}.png").resolve()
        if p.is_relative_to(OG_DIR.resolve()):
            p.unlink(missing_ok=True)
    except OSError:
        pass


def generate(card, slug):
    pal = PALETTES.get(card.get("style") or "clay", PALETTES["clay"])
    img = _gradient(pal["bg_top"], pal["bg_bot"]).convert("RGBA")

    m = 46
    rect = (m, m, W - m, H - m)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    ds.rounded_rectangle((rect[0] + 10, rect[1] + 16, rect[2] + 8, rect[3] + 14), radius=54, fill=pal["shadow"])
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    img.alpha_composite(shadow)
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle(rect, radius=54, fill=pal["panel"] + (255,))
    img.alpha_composite(panel)

    draw = ImageDraw.Draw(img)

    av_r = 112
    av_cx, av_cy = 212, H // 2
    av_box = (av_cx - av_r, av_cy - av_r)
    ring_pad = 12
    draw.ellipse((av_box[0] - ring_pad, av_box[1] - ring_pad, av_box[0] + 2 * av_r + ring_pad, av_box[1] + 2 * av_r + ring_pad), fill=pal["ring"] + (255,))
    ap = card.get("avatar_path")
    ap_file = BASE_DIR / ap.lstrip("/") if ap else None
    if ap_file and ap_file.exists():
        av = _circle_avatar(ap_file, av_r * 2)
        img.alpha_composite(av, av_box)
    else:
        draw.ellipse((av_box[0], av_box[1], av_box[0] + 2 * av_r, av_box[1] + 2 * av_r), fill=pal["ph"] + (255,))
        ini = (card.get("eng_name") or card.get("zh_name") or "?")[0].upper()
        f = _font(120, ini)
        bb = draw.textbbox((0, 0), ini, font=f)
        draw.text((av_cx - (bb[2] - bb[0]) / 2 - bb[0], av_cy - (bb[3] - bb[1]) / 2 - bb[1]), ini, font=f, fill=pal["accent"])

    x = 390
    right = W - 90
    maxw = right - x
    eng = card.get("eng_name") or ""
    zh = card.get("zh_name") or ""
    lang = card.get("lang_primary") or "en"
    primary, secondary = (zh, eng) if lang == "zh" else (eng, zh)
    title = card.get("title") or ""
    org = card.get("org") or ""
    slogan = card.get("slogan") or ""

    y = 150
    if primary:
        draw.text((x, y), primary, font=_font(78, primary), fill=pal["txt"]); y += 96
    if secondary:
        draw.text((x, y), secondary, font=_font(38, secondary), fill=pal["muted"]); y += 64
    line2 = title + ("  ·  " + org if (title and org) else org)
    if line2:
        y += 8
        draw.text((x, y), line2, font=_font(40, line2), fill=pal["txt"]); y += 62
    if slogan:
        y += 6
        f = _font(30, slogan)
        for ln in _wrap(draw, slogan, f, maxw):
            draw.text((x, y), ln, font=f, fill=pal["muted"]); y += 44

    fy = H - m - 70
    draw.line((x, fy - 14, x + 54, fy - 14), fill=pal["accent"], width=4)
    draw.text((x, fy), BRAND_DOMAIN, font=_font(28, BRAND_DOMAIN), fill=pal["accent"])

    OG_DIR.mkdir(parents=True, exist_ok=True)
    out = (OG_DIR / f"{slug}.png").resolve()
    if out.is_relative_to(OG_DIR.resolve()):
        img.convert("RGB").save(out, "PNG")
    return f"/static/og/{slug}.png"
