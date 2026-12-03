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
| `ADMIN_PREFIX` | 後台路徑前綴（例如 `/x8f2a9`），設了後台就變 `/x8f2a9/login`…，避免機器人掃 `/login` 觸發寄信。留空＝預設路徑 |
| `HOST` / `PORT` | 綁定位址與埠，預設 `127.0.0.1:18854`；容器才設 `HOST=0.0.0.0` |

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

本機跑起來後要讓別人用手機開名片，就得有一個公開 HTTPS 網址。**關鍵前提**：`PUBLIC_BASE` 一定要設成「別人實際打開的那個網址」，否則 OG 分享圖、QR code、複製出來的分享連結都會指回 `localhost` 而失效。依使用者有沒有網域分兩條路帶他做：

#### A. 沒有網域 —— 用隧道（Tunnel）把本機直接打到公網

不用買網域、不用開防火牆連接埠，隧道會給一個現成的 HTTPS 網址：

- **Cloudflare Tunnel 快速模式（最省事，免帳號）**：
  ```bash
  cloudflared tunnel --url http://localhost:18854
  ```
  會印出一個 `https://<隨機>.trycloudflare.com`。把它填進 `.env` 的 `PUBLIC_BASE`，重啟服務即可對外。
- **ngrok**：
  ```bash
  ngrok http 18854
  ```
  得到 `https://<隨機>.ngrok-free.app`，同樣填進 `PUBLIC_BASE`。

這類網址**每次重啟會變**，所以每次都要同步更新 `PUBLIC_BASE` 再重啟。適合展示 / 臨時分享；要長期穩定就走下面 B，或在 ngrok/Cloudflare 綁一個固定網域。

#### B. 有網域 —— 自己的網址 + 自動 TLS

1. 把網域（例如 `card.example.com`）的 DNS 指到伺服器：有公開 IP 就開一筆 A record 指過去；走 Cloudflare Tunnel 則用 CNAME（見下）。
2. 前面擺一層反向代理處理 HTTPS，兩種常見做法挑一個：
   - **Caddy（最簡單，自動申請 Let's Encrypt 憑證）**，Caddyfile 只要：
     ```
     card.example.com {
         reverse_proxy localhost:18854
     }
     ```
   - **Cloudflare 具名 Tunnel（不用開任何對外連接埠，TLS 在 Cloudflare 邊緣）**：
     ```bash
     cloudflared tunnel create namecard
     cloudflared tunnel route dns namecard card.example.com
     # 在 config.yml 的 ingress 指向 http://localhost:18854 後
     cloudflared tunnel run namecard
     ```
   （Nginx + certbot 也可以，只是要自己管憑證續期。）
3. `.env` 設 `PUBLIC_BASE=https://card.example.com`，順手把 `BRAND_DOMAIN=card.example.com`（OG 圖頁尾會顯示）。

#### 首頁導向

`HOME_SLUG` 填某張名片的 slug，首頁 `/` 就直接顯示那張（適合「這個站就是我的名片」）；留空則首頁顯示樣板入口頁。

### 4. OG 圖中文字型（Linux）

OG 分享圖用 PIL 畫中文，Linux 上要先裝字型否則中文變方塊：`sudo apt install fonts-wqy-zenhei fonts-dejavu`。

## 安全性（預設已內建，要向使用者說明）

這套服務預設就處理了常見攻擊面，架起來即安全，使用者不用自己額外加工。建置完可以直接告訴使用者「這些都幫你顧好了」：

- **登入**：OTP 6 位、10 分鐘有效；**OTP 與嘗試次數存在伺服器端**（`otps` 表，HMAC 雜湊），session cookie 只放 opaque `login_id`，攻擊者讀不到也猜不到。錯 5 次即鎖定、`secrets.compare_digest` 常數時間比對、登入前後都 `session.clear()`（防 session fixation）；寄送有全域冷卻防灌信；**正式環境（非 localhost）未設 Gmail 時直接拒絕登入**，不會把 OTP 印到 log。
- **XSS / 連結**：名片連結只接受 `http` / `https`（`_safe_url` / `_render_href`），`javascript:`、`data:` 等會被擋；Email 走 `_safe_email` 格式驗證；模板全程 Jinja2 自動跳脫；vCard 在 JS 端用 `|tojson` 注入並跳脫 vCard 特殊字元。
- **路徑穿越**：slug 由 `_slugify` 清掉 `/`、`\`、`..`（只留英數與中日韓字），檔案寫入再用 `is_relative_to` 鎖在 `static/avatars`、`static/og` 內；保留字（admin/login…）不會被當成名片 slug。
- **上傳**：頭像限白名單副檔名、5MB、Pillow `verify()` 確認是真的圖片、像素上限擋解壓縮炸彈；驗證失敗在寫 DB 前就擋掉（不留半張壞卡）。
- **注入**：`app/db.py` 全參數化查詢；`style` 走白名單、`template_of` 用 `.get()` 預設。
- **CSRF / 標頭 / cookie**：state-changing 的 POST 會比對 `Origin`（白名單外回 403）；session cookie `same_site=strict`，`PUBLIC_BASE` 為 https 時自動 `https_only` + HSTS；內建 CSP、`X-Content-Type-Options`、`X-Frame-Options`、`Referrer-Policy`。
- **邀請連結**：`secrets.token_urlsafe(16)`、30 分鐘有效、**單一連結使用次數上限 `MAX_INVITE_USES`（25）**、過期自動清除。
- **資源**：欄位長度與技能數量上限（`MAX_LEN` / `MAX_SKILLS`）；OG 繪圖丟 threadpool 不卡事件迴圈；SQLite 開 WAL + busy timeout。

**要提醒使用者自己做的**：
1. 對外時務必走 HTTPS（反向代理或隧道，見上面「對外公開」），cookie 的 Secure 與 HSTS 才會生效。`run.sh` 預設只綁 `127.0.0.1`，容器部署才設 `HOST=0.0.0.0`。
2. 正式環境建議在 `.env` 設一把夠長的 `SECRET_KEY`（留空會自動在 `data/secret.key` 產生 256-bit 金鑰，權限設為 600），不要外洩或進版控。
3. **對外時設一組秘密 `ADMIN_PREFIX`**（例如 `/x8f2a9`），後台登入／製作頁就不在固定的 `/login`、`/make`，機器人掃不到、也就無法亂觸發寄 OTP 信。這是除了寄信全域冷卻之外的第二道防線。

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
