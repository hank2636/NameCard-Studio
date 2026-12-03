<p align="center"><a href="README.md">繁體中文</a> · <b>English</b> · <a href="README.ja.md">日本語</a></p>

<p align="center">
  <img src="static/favicon.png" width="88" alt="Namecard Studio">
</p>

<h1 align="center">Namecard Studio</h1>

<p align="center">Build a free digital namecard for yourself and the friends around you — 14 live-preview styles, show your card off with ease<br>Supported links: Instagram, Threads, YouTube, LinkedIn, LINE, Website, card QR code</p>

<p align="center">
  <a href="https://agentsskills.io"><img alt="Agent Skill" src="https://img.shields.io/badge/Agent_Skill-agentsskills.io-5c5c5c?style=flat-square"></a>
  <img alt="license" src="https://img.shields.io/badge/license-Apache--2.0-2f6fe4?style=flat-square">
  <img alt="SKILL.md" src="https://img.shields.io/badge/SKILL.md-152_lines-5c5c5c?style=flat-square">
</p>

<p align="center">
  <img src="docs/preview.webp" width="860" alt="Template browsing: click a style on the left, the card on the right switches instantly">
</p>

<p align="center">
  <img src="docs/card-full-1.png" width="300" alt="Finished card page (top)">
  &nbsp;&nbsp;
  <img src="docs/card-full-2.png" width="300" alt="Finished card page (bottom)">
</p>
<p align="center"><sub>A full finished card page (it's long, so split in two): avatar, intro, expandable skill tags, social links, QR code, one-tap save-to-contacts</sub></p>

<p align="center">
  <img src="docs/make.png" width="520" alt="Card builder page">
</p>
<p align="center"><sub>Card builder — fill in the fields, generate a card in one click</sub></p>

Built with FastAPI. It ships 14 card styles you can preview live; sign in, fill in your details, and it produces a card page with its own URL, an OG share image, and a QR code.

Want to run your own namecard service for friends? Clone it, fill in your Gmail sending settings, and it runs.

## Build this service with AI (fastest)

This repo is itself an **Agent Skill** (see [`SKILL.md`](SKILL.md)). Hand it to your AI coding tool (Claude Code, Codex, Cursor…) and ask in your own words — it reads `SKILL.md` and stands the whole service up in your environment:

> Using this repo's SKILL.md, build me a digital namecard website on my machine.

The AI will, in order:

1. Copy `app/`, `templates/`, `static/` into your project and run `pip install -r requirements.txt`.
2. `cp .env.example .env` and walk you through `GMAIL_USER` / `GMAIL_APP_PASSWORD` / `OWNER_EMAIL` (how to get a Gmail app password is covered step by step in `SKILL.md`).
3. Run `./run.sh`, open `http://localhost:18854/ui` to see the styles and `/make` to build the first card.
4. To go public, set `PUBLIC_BASE` to your domain and put a reverse proxy in front for TLS.

You only need to prepare two things: a Gmail account with 2-step verification enabled (to send login codes), and an optional public domain. The AI handles the rest following `SKILL.md`.

## Features

- 14 styles: Clay, Soft, Lumina, Glow, Dreamy, Dusk, Glass, Igloo, Liquid, Paper, Dark Felt, Onyx, Mist, Abyss. Live preview in the sidebar; press ↑/↓ to switch and apply.
- The builder takes English and Chinese names (choose which leads), title, company, tagline, skill tags (each can carry a detail that expands on click), social links, email, phone, and LINE.
- Every card gets its own slug URL, a PIL-generated OG share image, a QR code, and a "copy card link" button.
- Login is via email OTP; the owner can generate invite links so others can create their own cards.

## Quick start

Requires Python 3.12. On Linux, install the CJK fonts for the OG images first: `fonts-wqy-zenhei` and `fonts-dejavu`.

```bash
pip install -r requirements.txt
cp .env.example .env          # fill in GMAIL_USER / GMAIL_APP_PASSWORD / OWNER_EMAIL
uvicorn app.main:app --host 0.0.0.0 --port 18854
```

Open `http://localhost:18854/ui` for the style preview and `/make` to build a card. The login code is sent to `OWNER_EMAIL` in `.env`.

## Configuration

| Variable | Description |
| --- | --- |
| `GMAIL_USER` / `GMAIL_APP_PASSWORD` | Gmail account and app password used to send the login OTP |
| `OWNER_EMAIL` | Site owner's inbox; the OTP is sent here |
| `PUBLIC_BASE` | Public URL, used for OG images / QR / share links |
| `BRAND_DOMAIN` | Brand domain text shown in the OG image footer |
| `HOME_SLUG` | Slug the home page `/` redirects to; leave empty to show the template entry |
| `SECRET_KEY` | Session key; leave empty to auto-generate at `data/secret.key` |
| `ADMIN_PREFIX` | Secret prefix for the admin paths (e.g. `/x8f2a9`) so bots can't hit `/login`; empty = default paths |
| `HOST` / `PORT` | Bind address and port, default `127.0.0.1:18854`; set `HOST=0.0.0.0` only in a container |

`data/` (the SQLite card database and the key), `.env`, user avatars, and real card OG images are all kept out of version control, so it's safe to make public.

## Security

Sensible defaults ship out of the box, so a self-hoster doesn't have to configure anything:

- Login codes (OTP) are 6 digits, valid for 10 minutes, locked and invalidated after 5 wrong tries; sending is rate-limited so the inbox can't be flooded.
- Card links accept only `http` / `https` — dangerous schemes like `javascript:` are blocked; the save-to-contacts vCard escapes special characters, and the email field is format-checked.
- All output is auto-escaped by Jinja2; every SQL query is parameterized; uploaded avatars are verified to be real images, capped at 5MB, with an extension allowlist.
- Built-in security headers (CSP, nosniff, X-Frame-Options, Referrer-Policy); over HTTPS it also sets HSTS and a Secure cookie.
- Field lengths and the number of skill tags are capped to prevent bloat; `.env`, the database, keys, and user avatars are all kept out of version control.
- OTP sending has a global cooldown; set a secret `ADMIN_PREFIX` for public deployments so the admin pages aren't at the fixed `/login` / `/make`, keeping bots from finding and triggering email sends.

A few things to do yourself: let `SECRET_KEY` auto-generate (or set a long one), serve over HTTPS when going public (see Deployment below), and set an `ADMIN_PREFIX` only you know.

## Deployment

In production, run `app.main:app` via any ASGI method (systemd + uvicorn, gunicorn with a uvicorn worker, or a container). To let people open a card on their phone you need a public HTTPS URL, and `PUBLIC_BASE` must be set to the exact URL people actually open — otherwise the OG images, QR codes, and share links point back at `localhost`.

**No domain** — use a tunnel to expose the local app, no domain to buy and no ports to open:

```bash
cloudflared tunnel --url http://localhost:18854   # gives https://xxx.trycloudflare.com
# or: ngrok http 18854
```

Put the URL you get into `PUBLIC_BASE`. These URLs change on each restart, so they suit demos / one-off sharing.

**Have a domain** — point DNS at your server and put a reverse proxy in front for TLS:

```
# Caddyfile (auto Let's Encrypt certificates)
card.example.com {
    reverse_proxy localhost:18854
}
```

Or use a Cloudflare named Tunnel (no inbound ports to open). Then set `PUBLIC_BASE=https://card.example.com` and `BRAND_DOMAIN=card.example.com`.

## Project layout

```
app/
  main.py      routes, card rendering, login/invite flow
  db.py        SQLite access and field normalization
  og.py        PIL-generated OG share images (a palette per style)
  styles.py    style registry (order = sidebar order)
  mailer.py    Gmail SMTP for the OTP
templates/
  styles/      one card template per style (clay.html is the splice base)
  ui.html make.html made.html login.html verify.html admin.html
static/        static assets beyond the swatches, font background images, favicon
```

To add or change a style, read `CLAUDE.md` first — it documents the shared splice structure and the steps for adding a new style.
