# CLAUDE.md — Namecard Studio

給在這個 repo 工作的 AI coding agent 的導覽。先讀這份再動手。

## 這是什麼

自架數位名片產生器。FastAPI + SQLite + Jinja2 + Starlette SessionMiddleware。使用者登入（Email OTP）後製作名片，每張名片有獨立 slug 網址、PIL 產生的 OG 分享圖與 QR code。14 套視覺風格可即時預覽。

## 跑起來

```bash
pip install -r requirements.txt
cp .env.example .env     # 填 Gmail 寄信與 OWNER_EMAIL
uvicorn app.main:app --port 18854
```

資料在 `data/cards.db`（SQLite），首次啟動自動建表、產生 `data/secret.key`、生成各風格 demo 的 OG 圖。

## 檔案地圖

- `app/main.py` — 路由全部在這。`_render_card()` 組出模板 context；`DEMO_CARD` 是 `/demo` 用的假資料；登入走 `/login`→OTP→`/verify`；`/invite/{token}` 讓擁有者邀請他人建卡。
- `app/db.py` — SQLite 存取。欄位定義在 `_COLUMNS`，可編輯欄位在 `_EDITABLE`。`_norm_skills()` 把技能正規化成 `[{"name","desc"}]`（相容舊的純字串）。新增欄位：改 `_COLUMNS` + `CREATE TABLE` + 一段 `ALTER TABLE` try/except 遷移。
- `app/og.py` — PIL 畫 1200×630 OG 圖。每套風格一組配色在 `PALETTES`。`generate(card, slug)` 依 `lang_primary` 決定中英文主副。頁尾網域用 `BRAND_DOMAIN` 環境變數。
- `app/styles.py` — 風格註冊表 `STYLES`。**dict 的順序就是側欄顯示順序。** `style_list()` 照它輸出。
- `app/mailer.py` — Gmail SMTP 寄 OTP。
- `templates/styles/*.html` — 每套風格一份卡片模板。
- `templates/ui.html` — 樣板預覽頁（側欄 picker + iframe 預覽，支援上下鍵切換）。`make.html`/`made.html` 製作與完成頁，`login.html`/`verify.html` 登入，`admin.html` 管理。

## 風格的 splice 共用結構（重要）

14 套風格模板的「HTML 骨架 + JS + 第二個 `<style>`」是從 `templates/styles/clay.html` 複製 propagate 出來的，各風格只有**第一個 `<style>` 區塊**不同（那是該風格的專屬 CSS）。

- 改版面結構、JS、或跨風格共用 CSS（放在 clay.html 的**第二個** `<style>`）→ 改 clay.html 後重新 splice 到其他風格。
- 改單一風格的外觀 → 只動那支的第一個 `<style>`。
- `dark-felt.html` 是獨立手寫的，不走 splice，要手動同步。

新增一套風格：在 `app/styles.py` 的 `STYLES` 加一筆（決定順序）→ 建 `templates/styles/<id>.html`（複製 clay 骨架、換第一個 `<style>`）→ 在 `app/og.py` 的 `PALETTES` 加同名配色 → 在 `templates/ui.html` 加一條 `.sw-<id>` swatch CSS。

## 慣例

- 全站 UI 文字繁體中文。
- 真實資料（`.env`、`data/`、使用者頭像、真人 OG 圖）都在 `.gitignore`，不要 commit。
- 不寫無意義的行內註解與 docstring；命名直白。
- 表單重複欄位用 FastAPI 的 `list[str] = Form([])`（例如 `skill_name`、`skill_desc` 平行陣列）。
