# 名片產生器平台 — 後端

FastAPI + SQLite 的單人名片後台與公開名片頁。登入採 Email OTP（只寄給站長），
登入後可建卡，建好的名片以 slug 對外公開。

## 啟動

```
./run.sh                    # 預設 port 18854
```

Python：`python3`，依賴見 `requirements.txt`。

## 設定（環境變數，可寫在 .env）

| 變數 | 預設 | 說明 |
|------|------|------|
| SECRET_KEY | 無則讀/寫 `data/secret.key` | session 簽章金鑰 |
| GMAIL_USER | 空 | 寄 OTP 的 Gmail 帳號 |
| GMAIL_APP_PASSWORD | 空 | Gmail 應用程式密碼 |
| OWNER_EMAIL | owner@example.com | OTP 收件者（站長） |
| PUBLIC_BASE | http://localhost:18854 | 對外名片網址前綴 |
| PORT | 18854 | 服務埠 |

`GMAIL_USER` 或 `GMAIL_APP_PASSWORD` 留空時不寄信，改把 OTP 印到 stdout
（`[DEV-OTP] <email> -> <code>`），方便本機測試。

## 路由

| 方法 | 路徑 | 說明 |
|------|------|------|
| GET | `/` | 轉 `/ui` |
| GET | `/ui` | 首頁（風格選擇、預覽入口） |
| GET | `/preview?style=` | 用 DEMO 假資料預覽指定風格 |
| GET | `/make` | 建卡表單（需登入，否則轉 `/login`） |
| POST | `/make` | 建卡（multipart，需登入），成功轉 `/made` |
| GET | `/made?slug=` | 建卡完成頁，顯示公開網址 |
| GET | `/login` | 輸入信箱請求 OTP |
| POST | `/login` | 產生 6 碼 OTP 寄站長，60 秒內限發一次 |
| GET | `/verify` | 輸入 OTP |
| POST | `/verify` | 驗證 OTP，成功登入轉 `/make` |
| GET | `/logout` | 清 session |
| GET | `/{slug}` | 公開名片頁（catch-all，註冊在最後） |

## 資料模型 `cards`（SQLite `data/cards.db`）

id、slug(UNIQUE)、eng_name、zh_name、title、org、slogan、skills(JSON array 字串)、
avatar_path、threads、instagram、linkedin、website、email、line_url、phone、
style(預設 clay)、created_at(ISO 台北時間)。

## slug 規則

eng_name 轉小寫、非 `[a-z0-9]` 換 `-`、去頭尾 `-`，再接 `-` 與 zh_name 原字。
重複時尾端加 `-2`、`-3`…。例：`Alice` + `小美` → `alice-小美`。

## 風格

`app/styles.py` 的 `STYLES` 管理。目前只有 `clay`（軟陶 Claymorphism），
模板在 `templates/styles/clay.html`。新增風格在此註冊即可。

## 連結列 build_links

依序收非空：threads、instagram、email、line、web(website)、linkedin。
每筆 `{key, label, href, sub, blank}`，key 需與 clay.html 的 icon macro 一致
（`threads/instagram/email/line/web/linkedin`）。
