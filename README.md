<p align="center"><b>繁體中文</b> · <a href="README.en.md">English</a> · <a href="README.ja.md">日本語</a></p>

<p align="center">
  <img src="static/favicon.png" width="88" alt="Namecard Studio">
</p>

<h1 align="center">Namecard Studio</h1>

<p align="center">為自己與周圍的朋友打造免費的數位名片 — 14 套即時預覽風格、輕鬆展示個人名片<br>支援連結：Instagram、Threads、YouTube、LinkedIn、LINE、Website、名片 QR code</p>

<p align="center">
  <a href="https://agentsskills.io"><img alt="Agent Skill" src="https://img.shields.io/badge/Agent_Skill-agentsskills.io-5c5c5c?style=flat-square"></a>
  <img alt="license" src="https://img.shields.io/badge/license-Apache--2.0-2f6fe4?style=flat-square">
  <img alt="SKILL.md" src="https://img.shields.io/badge/SKILL.md-152_lines-5c5c5c?style=flat-square">
</p>

<p align="center">
  <img src="docs/preview.webp" width="860" alt="樣板瀏覽：點左側樣板，右側即時切換風格">
</p>

<p align="center">
  <img src="docs/card-full-1.png" width="300" alt="成品名片頁（上半）">
  &nbsp;&nbsp;
  <img src="docs/card-full-2.png" width="300" alt="成品名片頁（下半）">
</p>
<p align="center"><sub>完整成品名片頁（較長，拆成上下兩段）：頭像、介紹、可展開技能標籤、各社群連結、QR code、一鍵儲存聯絡人</sub></p>

<p align="center">
  <img src="docs/make.png" width="520" alt="製作卡片頁">
</p>
<p align="center"><sub>製作卡片頁 — 填好資料，一鍵生成名片</sub></p>

用 FastAPI 寫成，內建 14 套可即時預覽的卡片風格，登入後填資料就能產出一張有獨立網址、OG 分享圖與 QR code 的名片頁。

想自己開一個名片服務給朋友用，clone 下來、填好 Gmail 寄信設定就能跑。

## 用 AI 幫你建這套服務（最快）

這個 repo 本身就是一份 **Agent Skill**（見 [`SKILL.md`](SKILL.md)）。把它交給你的 AI coding 工具（Claude Code、Codex、Cursor…），用自己的話講一句就行，它會讀 `SKILL.md`，照著把整套服務架在你的環境裡：

> 照這個 repo 的 SKILL.md，在我的電腦幫我建一套數位名片網站。

AI 會依序幫你做：

1. 把 `app/`、`templates/`、`static/` 複製到你的專案，`pip install -r requirements.txt`。
2. `cp .env.example .env`，帶你填 `GMAIL_USER` / `GMAIL_APP_PASSWORD` / `OWNER_EMAIL`（Gmail 應用程式密碼怎麼拿，`SKILL.md` 有逐步教學）。
3. 跑 `./run.sh`，開 `http://localhost:18854/ui` 看樣板、`/make` 做第一張名片。
4. 要對外就把 `PUBLIC_BASE` 換成你的網域、前面擺反向代理處理 TLS。

你要準備的只有兩樣：一個開了兩步驟驗證的 Gmail 帳號（用來寄登入碼），以及選配的對外網域。其餘 AI 會按 `SKILL.md` 一步步帶你完成。

## 功能

- 14 套風格：軟陶、柔白、光映、流光、粉彩、暮藍、霧玻璃、冰晶、液光、紙雕、暗絨、曜黑、山嵐、深海。側欄即時預覽，上下鍵可切換套用。
- 製作頁可填中英文姓名（可切換哪個為主）、職稱、公司、標語、技能標籤（每個標籤可附詳細說明，點擊展開）、各社群連結、Email、電話、LINE。
- 每張名片有自己的 slug 網址、PIL 產生的 OG 分享圖、QR code 與「複製名片連結」。
- 登入走 Email OTP；擁有者可產生邀請連結讓別人也能建立自己的名片。

## 快速開始

需要 Python 3.12。OG 圖的中文字型在 Linux 上請先裝 `fonts-wqy-zenhei` 與 `fonts-dejavu`。

```bash
pip install -r requirements.txt
cp .env.example .env          # 填 GMAIL_USER / GMAIL_APP_PASSWORD / OWNER_EMAIL
uvicorn app.main:app --host 0.0.0.0 --port 18854
```

開 `http://localhost:18854/ui` 看樣板預覽、`/make` 製作名片。登入驗證碼會寄到 `.env` 的 `OWNER_EMAIL`。

## 設定

| 變數 | 說明 |
| --- | --- |
| `GMAIL_USER` / `GMAIL_APP_PASSWORD` | 寄送登入 OTP 的 Gmail 帳號與應用程式密碼 |
| `OWNER_EMAIL` | 網站擁有者信箱，OTP 寄到這 |
| `PUBLIC_BASE` | 對外網址，OG 圖 / QR / 分享連結用 |
| `BRAND_DOMAIN` | OG 圖頁尾顯示的品牌網域文字 |
| `HOME_SLUG` | 首頁 `/` 要導向的名片 slug，留空則顯示樣板入口 |
| `SECRET_KEY` | Session 金鑰，留空會自動產生在 `data/secret.key` |
| `ADMIN_PREFIX` | 後台路徑前綴（例如 `/x8f2a9`），避免機器人掃到 `/login`；留空＝預設路徑 |
| `HOST` / `PORT` | 綁定位址與埠，預設 `127.0.0.1:18854`，容器才設 `HOST=0.0.0.0` |

`data/`（SQLite 名片資料庫、金鑰）、`.env`、使用者頭像與真實名片 OG 圖都不會進版控，放心公開。

## 安全性

這套服務預設就把常見風險擋在前面，自架者不用額外設定：

- 登入碼（OTP）6 位、10 分鐘有效、錯 5 次即鎖定並失效；寄送有冷卻，避免信箱被灌爆。
- 名片連結只接受 `http` / `https`，`javascript:` 等危險連結會被擋掉；儲存聯絡人的 vCard 會跳脫特殊字元，Email 格式會驗證。
- 所有輸出經 Jinja2 自動跳脫；SQL 全參數化查詢；上傳頭像會驗證是真的圖片、限 5MB、副檔名白名單。
- 內建安全標頭（CSP、nosniff、X-Frame-Options、Referrer-Policy）；走 HTTPS 時自動加上 HSTS 與 Secure cookie。
- 欄位與技能數量都有長度上限，避免被塞爆；`.env`、資料庫、金鑰、使用者頭像都不進版控。
- OTP 寄送有全域冷卻；對外時再設一組秘密 `ADMIN_PREFIX`，後台就不在固定的 `/login`、`/make`，機器人掃不到、無法亂觸發寄信。

你只要做幾件事：讓 `SECRET_KEY` 自動產生（或自己設一把夠長的）、對外時走 HTTPS（見下方「部署」），並設一組只有你知道的 `ADMIN_PREFIX`。

## 部署

正式環境用任一 ASGI 方式跑 `app.main:app`（systemd + uvicorn、gunicorn with uvicorn worker、容器皆可）。要讓別人用手機開名片得有一個公開 HTTPS 網址，而且 `PUBLIC_BASE` 一定要設成「別人實際打開的那個網址」，不然 OG 圖、QR code、分享連結會指回 `localhost`。

**沒有網域** — 用隧道把本機打到公網，不用買網域也不用開連接埠：

```bash
cloudflared tunnel --url http://localhost:18854   # 得到 https://xxx.trycloudflare.com
# 或 ngrok http 18854
```

把拿到的網址填進 `.env` 的 `PUBLIC_BASE`。這類網址每次重啟會變，適合展示 / 臨時分享。

**有網域** — 指 DNS 到你的伺服器，前面擺反向代理處理 TLS：

```
# Caddyfile（自動申請 Let's Encrypt 憑證）
card.example.com {
    reverse_proxy localhost:18854
}
```

或用 Cloudflare 具名 Tunnel（不用開對外連接埠）。接著 `PUBLIC_BASE=https://card.example.com`、`BRAND_DOMAIN=card.example.com`。

## 專案結構

```
app/
  main.py      路由、名片渲染、登入/邀請流程
  db.py        SQLite 存取與欄位正規化
  og.py        PIL 產生 OG 分享圖（每套風格一組配色）
  styles.py    風格註冊表（順序 = 側欄顯示順序）
  mailer.py    Gmail SMTP 寄 OTP
templates/
  styles/      14 套風格各一份卡片模板（clay.html 為 splice 基底）
  ui.html make.html made.html login.html verify.html admin.html
static/        swatch 以外的靜態資源、字型背景圖、favicon
```

要擴充或改風格，先讀 `CLAUDE.md`，裡面說明了 splice 共用結構與新增風格的步驟。
