# AGENTS.md

這個 repo 是一套**完整可運作**的數位名片平台（FastAPI + SQLite + Jinja2），本身就是成品。要在使用者環境裡建起同一套服務，直接用隨附原始碼，不要從零重寫。

## 建置與啟動

```bash
pip install -r requirements.txt          # Python 3.12；Linux 另裝 fonts-wqy-zenhei fonts-dejavu
cp .env.example .env                      # 填 GMAIL_USER / GMAIL_APP_PASSWORD / OWNER_EMAIL
./run.sh                                  # = uvicorn app.main:app --host 0.0.0.0 --port 18854
```

開 `http://localhost:18854/ui`（樣板預覽）、`/make`（製作名片）。沒填 Gmail 時 OTP 會印到 stdout。

## 延伸閱讀

- `SKILL.md` — 完整建置步驟、架構地圖、擴充風格的 splice 慣例（給 agent 的主要入口）。
- `CLAUDE.md` — 同等的專案脈絡說明。
- `README.md` — 給人類讀者的介紹與設定表。
- `SPEC.md` — 後端規格細節。

擴充風格、加卡片欄位、改外觀的做法都在 `SKILL.md`。真實資料（`.env`、`data/`、頭像、真實 OG 圖）都在 `.gitignore`，不要 commit。
