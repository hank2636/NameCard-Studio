---
name: namecard-studio
description: Build a self-hostable digital namecard (digital business card) website. Ships a complete FastAPI + SQLite + Jinja2 reference implementation that generates shareable per-person card pages with 14 visual styles (claymorphism, glassmorphism, neumorphism, photo-background, dark), auto-generated OG share images, QR codes, and email-OTP owner login with invite links. Use when someone wants to create a digital business-card platform, namecard generator, personal card site, or asks to "build my own card website / 數位名片網站" — copy the bundled source under app/, templates/, static/ into the target project and configure via .env.
---

# Namecard Studio — 打造一套數位名片網站

這個 skill 隨附一套**完整可運作**的數位名片平台原始碼。別人的 Claude Code / Codex 讀到這份就能照著在使用者的環境裡架起一模一樣的服務，不用從零重寫。

## 這套服務是什麼

自架的數位名片產生器。登入（Email OTP）後填資料，就產出一張有獨立網址、OG 分享圖與 QR code 的名片頁，附 14 套可即時預覽的視覺風格。站長可發邀請連結讓別人也建自己的名片。

技術棧：FastAPI + SQLite + Jinja2 + Starlette SessionMiddleware + Pillow（OG 圖）+ Gmail SMTP（寄 OTP）。純 Python，無前端 build step。

## 怎麼用這個 skill 建出服務

隨附的原始碼就是成品本身。照這幾步把它立起來：

1. 把這個 skill 目錄裡的 `app/`、`templates/`、`static/`、`requirements.txt`、`run.sh`、`.env.example` 複製到使用者的專案資料夾。
2. `pip install -r requirements.txt`（需 Python 3.12）。Linux 上 OG 圖的中文字型請裝 `fonts-wqy-zenhei` 與 `fonts-dejavu`。
3. `cp .env.example .env`，填 `GMAIL_USER` / `GMAIL_APP_PASSWORD`（Gmail 應用程式密碼，非登入密碼）/ `OWNER_EMAIL`。沒填 Gmail 時會把 OTP 印到 stdout，方便本機測。
4. `./run.sh`（或 `uvicorn app.main:app --host 0.0.0.0 --port 18854`）。
5. 開 `http://localhost:18854/ui` 看樣板、`/make` 製作名片。要對外就把 `PUBLIC_BASE` 設成實際網域、前面擺反向代理處理 TLS。

首次啟動會自動建 `data/cards.db`、產生 `data/secret.key`、生成各風格 demo 的 OG 圖。

## 設定（環境變數）

| 變數 | 說明 |
| --- | --- |
| `GMAIL_USER` / `GMAIL_APP_PASSWORD` | 寄登入 OTP 的 Gmail 帳號與應用程式密碼 |
| `OWNER_EMAIL` | 站長信箱，OTP 寄到這 |
| `PUBLIC_BASE` | 對外網址，OG 圖 / QR / 分享連結用 |
| `BRAND_DOMAIN` | OG 分享圖頁尾顯示的品牌網域文字 |
| `HOME_SLUG` | 首頁 `/` 要導向的名片 slug，留空則顯示樣板入口 |
| `SECRET_KEY` | Session 金鑰，留空自動產生在 `data/secret.key` |

## 要帶使用者完成的事

建置時這幾件事得使用者自己準備，agent 要主動問、並一步步帶他做，不要只丟一句「填好 .env」：

### 1. Gmail 應用程式密碼（寄登入 OTP 用）

登入碼走 Gmail SMTP，需要「應用程式密碼」，**不是** Gmail 的登入密碼。帶使用者這樣拿：

1. 進 Google 帳號 → 安全性（<https://myaccount.google.com/security>），先開啟**兩步驟驗證**；沒開就產生不了應用程式密碼。
2. 到 <https://myaccount.google.com/apppasswords>（或在帳號設定搜尋「應用程式密碼 / App passwords」）。
3. 隨便取個名稱（例如 `namecard`）按產生，會得到一組 **16 碼**密碼。
4. 把那 16 碼（去掉空格）填進 `.env` 的 `GMAIL_APP_PASSWORD`；`GMAIL_USER` 填這個 Gmail 地址；`OWNER_EMAIL` 填要收登入碼的信箱（通常同一個）。

### 2. 想先本機測、還沒設 Gmail

`GMAIL_USER` / `GMAIL_APP_PASSWORD` 留空即可——這時 OTP 不寄信，直接印在終端機（`[DEV-OTP] <email> -> 123456`），用那串就能登入 `/make`。適合先把服務跑起來看效果。

### 3. 對外公開（選配）

- `PUBLIC_BASE` 設成實際網域，OG 分享圖 / QR / 分享連結才會指對。
- 前面擺反向代理（Caddy / Nginx / Cloudflare Tunnel）處理 TLS。
- `HOME_SLUG` 填某張名片的 slug，首頁 `/` 就直接顯示那張；留空則首頁顯示樣板入口。

### 4. OG 圖中文字型（Linux）

OG 分享圖用 PIL 畫中文，Linux 上要先裝字型否則中文變方塊：`sudo apt install fonts-wqy-zenhei fonts-dejavu`。

## 架構地圖

- `app/main.py` — 所有路由。`_render_card()` 組模板 context；`DEMO_CARD` 是 `/demo` 假資料；登入 `/login`→OTP→`/verify`；`/invite/{token}` 讓站長邀請他人建卡；`/{slug}` catch-all 放最後。
- `app/db.py` — SQLite 存取。欄位在 `_COLUMNS`、可編輯欄位在 `_EDITABLE`。`_norm_skills()` 把技能正規化成 `[{"name","desc"}]`（相容舊純字串）。加欄位：改 `_COLUMNS` + `CREATE TABLE` + 一段 `ALTER TABLE` try/except 遷移。
- `app/og.py` — Pillow 畫 1200×630 OG 圖，每套風格一組配色在 `PALETTES`；`generate(card, slug)` 依 `lang_primary` 決定中英文主副；頁尾網域讀 `BRAND_DOMAIN`。
- `app/styles.py` — 風格註冊表 `STYLES`。**dict 順序 = 側欄顯示順序**，`style_list()` 照它輸出。
- `app/mailer.py` — Gmail SMTP 寄 OTP，無憑證時印 stdout。
- `templates/styles/*.html` — 每套風格一份卡片模板。
- `templates/{ui,make,made,login,verify,admin}.html` — 預覽/製作/完成/登入/後台頁。`ui.html` 側欄 picker＋iframe 預覽，支援上下鍵切換套用。

## 風格的 splice 共用結構（擴充時的關鍵）

14 套風格模板的「HTML 骨架＋JS＋第二個 `<style>`」都是從 `templates/styles/clay.html` 複製 propagate 出來的，各風格只有**第一個 `<style>` 區塊**不同（該風格專屬 CSS）。

- 改版面結構、JS、或跨風格共用 CSS（放 clay.html 的**第二個** `<style>`）→ 改 clay.html 後重新 splice 到其他風格。
- 改單一風格外觀 → 只動那支的第一個 `<style>`。
- `dark-felt.html` 是獨立手寫、不走 splice，要手動同步。

**新增一套風格**：`app/styles.py` 的 `STYLES` 加一筆（決定順序）→ 建 `templates/styles/<id>.html`（複製 clay 骨架、換第一個 `<style>`）→ `app/og.py` 的 `PALETTES` 加同名配色 → `templates/ui.html` 加一條 `.sw-<id>` swatch CSS。

## 慣例

- 全站 UI 文字繁體中文（要改語言就改模板字串）。
- 真實資料（`.env`、`data/`、使用者頭像、真實名片 OG 圖）都在 `.gitignore`，別 commit。
- 表單重複欄位用 FastAPI 的 `list[str] = Form([])`（例如 `skill_name`、`skill_desc` 平行陣列）。
- 程式風格乾淨直白，不寫無意義註解與 docstring。

更長的設計細節在同目錄的 `CLAUDE.md` 與 `SPEC.md`；人類讀者看 `README.md`。
