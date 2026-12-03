<p align="center"><a href="README.md">繁體中文</a> · <a href="README.en.md">English</a> · <b>日本語</b></p>

<p align="center">
  <img src="static/favicon.png" width="88" alt="Namecard Studio">
</p>

<h1 align="center">Namecard Studio</h1>

<p align="center">自分と周りの友達のために、無料のデジタル名刺を — 14 種のライブプレビュースタイル、個人名刺を手軽に見せる<br>対応リンク：Instagram、Threads、YouTube、LinkedIn、LINE、Website、名刺 QR コード</p>

<p align="center">
  <a href="https://agentsskills.io"><img alt="Agent Skill" src="https://img.shields.io/badge/Agent_Skill-agentsskills.io-5c5c5c?style=flat-square"></a>
  <img alt="license" src="https://img.shields.io/badge/license-Apache--2.0-2f6fe4?style=flat-square">
  <img alt="SKILL.md" src="https://img.shields.io/badge/SKILL.md-152_lines-5c5c5c?style=flat-square">
</p>

<p align="center">
  <img src="docs/preview.webp" width="860" alt="テンプレート閲覧：左のスタイルをクリックすると右のカードが即座に切り替わる">
</p>

<p align="center">
  <img src="docs/card-full-1.png" width="300" alt="完成した名刺ページ（上）">
  &nbsp;&nbsp;
  <img src="docs/card-full-2.png" width="300" alt="完成した名刺ページ（下）">
</p>
<p align="center"><sub>完成した名刺ページ全体（長いので上下 2 枚に分割）：アバター、紹介文、展開できるスキルタグ、各種 SNS リンク、QR コード、ワンタップで連絡先保存</sub></p>

<p align="center">
  <img src="docs/make.png" width="520" alt="名刺作成ページ">
</p>
<p align="center"><sub>作成ページ — 項目を入力してワンクリックで名刺を生成</sub></p>

FastAPI で書かれています。14 種のカードスタイルをその場でプレビューでき、ログインして情報を入力すると、専用 URL・OG シェア画像・QR コードを備えた名刺ページが生成されます。

友達向けに自分の名刺サービスを立てたいなら、クローンして Gmail の送信設定を入れるだけで動きます。

## AI にこのサービスを作らせる（最速）

このリポジトリ自体が **Agent Skill** です（[`SKILL.md`](SKILL.md) を参照）。AI コーディングツール（Claude Code、Codex、Cursor…）に渡し、自分の言葉で一言伝えるだけで、`SKILL.md` を読んであなたの環境にサービス一式を立ち上げます：

> このリポジトリの SKILL.md に従って、私の環境にデジタル名刺サイトを作って。

AI は順番にこれを行います：

1. `app/`、`templates/`、`static/` をあなたのプロジェクトにコピーし、`pip install -r requirements.txt` を実行。
2. `cp .env.example .env` を行い、`GMAIL_USER` / `GMAIL_APP_PASSWORD` / `OWNER_EMAIL` の入力を案内（Gmail アプリパスワードの取得方法は `SKILL.md` に手順あり）。
3. `./run.sh` を実行し、`http://localhost:18854/ui` でスタイルを確認、`/make` で最初の名刺を作成。
4. 公開する場合は `PUBLIC_BASE` を自分のドメインに設定し、前段にリバースプロキシを置いて TLS を処理。

用意するのは 2 つだけ：2 段階認証を有効にした Gmail アカウント（ログインコード送信用）と、任意で公開用ドメイン。あとは AI が `SKILL.md` に沿って進めます。

## 機能

- 14 種のスタイル：Clay、Soft、Lumina、Glow、Dreamy、Dusk、Glass、Igloo、Liquid、Paper、Dark Felt、Onyx、Mist、Abyss。サイドバーでライブプレビューでき、↑/↓ キーで切り替え・適用できます。
- 作成ページでは英語名・中国語名（どちらを主にするか選択可）、肩書き、会社、タグライン、スキルタグ（各タグに詳細説明を付けられ、クリックで展開）、各種 SNS リンク、メール、電話、LINE を入力できます。
- 各名刺は固有の slug URL、PIL で生成される OG シェア画像、QR コード、「名刺リンクをコピー」ボタンを持ちます。
- ログインはメール OTP。オーナーは招待リンクを発行して、他の人も自分の名刺を作れるようにできます。

## クイックスタート

Python 3.12 が必要です。Linux では OG 画像用の CJK フォントを先に入れてください：`fonts-wqy-zenhei` と `fonts-dejavu`。

```bash
pip install -r requirements.txt
cp .env.example .env          # GMAIL_USER / GMAIL_APP_PASSWORD / OWNER_EMAIL を入力
uvicorn app.main:app --host 0.0.0.0 --port 18854
```

`http://localhost:18854/ui` でスタイルプレビュー、`/make` で名刺作成。ログインコードは `.env` の `OWNER_EMAIL` に届きます。

## 設定

| 変数 | 説明 |
| --- | --- |
| `GMAIL_USER` / `GMAIL_APP_PASSWORD` | ログイン OTP 送信用の Gmail アカウントとアプリパスワード |
| `OWNER_EMAIL` | サイトオーナーの受信箱。OTP はここに届く |
| `PUBLIC_BASE` | 公開 URL。OG 画像 / QR / シェアリンクに使用 |
| `BRAND_DOMAIN` | OG 画像のフッターに表示するブランドドメイン文字列 |
| `HOME_SLUG` | トップ `/` のリダイレクト先 slug。空ならテンプレート入口を表示 |
| `SECRET_KEY` | セッションキー。空なら `data/secret.key` に自動生成 |
| `ADMIN_PREFIX` | 管理画面パスの接頭辞（例 `/x8f2a9`）。ボットに `/login` を見つけさせない。空＝デフォルトパス |
| `HOST` / `PORT` | バインドアドレスとポート。既定 `127.0.0.1:18854`、コンテナのみ `HOST=0.0.0.0` |

`data/`（SQLite 名刺データベースと鍵）、`.env`、ユーザーのアバター、実際の名刺 OG 画像はすべてバージョン管理から除外されるので、安心して公開できます。

## セキュリティ

よくあるリスクはデフォルトで対策済みなので、セルフホストする人が別途設定する必要はありません：

- ログインコード（OTP）は 6 桁・10 分有効、5 回間違えるとロックして無効化。送信にはクールダウンがあり、受信箱を溢れさせられません。
- 名刺のリンクは `http` / `https` のみ許可し、`javascript:` などの危険なスキームはブロック。連絡先保存の vCard は特殊文字をエスケープし、メール形式も検証します。
- 出力はすべて Jinja2 で自動エスケープ、SQL はすべてパラメータ化。アップロードされたアバターは本物の画像か検証し、5MB 上限・拡張子許可リスト付き。
- セキュリティヘッダー（CSP、nosniff、X-Frame-Options、Referrer-Policy）を標準装備。HTTPS 経由なら HSTS と Secure クッキーも付与します。
- 各項目の長さとスキルタグ数に上限を設定。`.env`・データベース・鍵・ユーザーアバターはすべてバージョン管理外です。
- OTP 送信にはグローバルなクールダウンがあり、公開時は秘密の `ADMIN_PREFIX` を設定すれば管理画面が固定の `/login`・`/make` でなくなり、ボットに見つけられてメール送信を誘発されません。

やること：`SECRET_KEY` を自動生成させる（または十分に長いものを設定）、公開時は HTTPS で配信する（下記「デプロイ」参照）、そして自分だけが知る `ADMIN_PREFIX` を設定する。

## デプロイ

本番では `app.main:app` を任意の ASGI 方式で実行します（systemd + uvicorn、uvicorn ワーカーの gunicorn、コンテナなど）。スマホで名刺を開いてもらうには公開 HTTPS URL が必要で、`PUBLIC_BASE` は「相手が実際に開く URL」そのものに設定しないと、OG 画像・QR コード・共有リンクが `localhost` を指してしまいます。

**ドメインなし** — トンネルでローカルを公開。ドメイン購入もポート開放も不要：

```bash
cloudflared tunnel --url http://localhost:18854   # https://xxx.trycloudflare.com が得られる
# または: ngrok http 18854
```

得られた URL を `PUBLIC_BASE` に入れます。この種の URL は再起動のたびに変わるので、デモや一時的な共有向けです。

**ドメインあり** — DNS をサーバーに向け、前段にリバースプロキシを置いて TLS を処理：

```
# Caddyfile（Let's Encrypt 証明書を自動取得）
card.example.com {
    reverse_proxy localhost:18854
}
```

または Cloudflare の名前付き Tunnel（受信ポートの開放不要）。そのあと `PUBLIC_BASE=https://card.example.com`、`BRAND_DOMAIN=card.example.com` を設定します。

## プロジェクト構成

```
app/
  main.py      ルーティング、名刺レンダリング、ログイン/招待フロー
  db.py        SQLite アクセスとフィールド正規化
  og.py        PIL による OG シェア画像生成（スタイルごとに配色）
  styles.py    スタイルレジストリ（順序 = サイドバーの表示順）
  mailer.py    OTP 送信用 Gmail SMTP
templates/
  styles/      スタイルごとに 1 枚のカードテンプレート（clay.html が splice のベース）
  ui.html make.html made.html login.html verify.html admin.html
static/        swatch 以外の静的アセット、フォント・背景画像、favicon
```

スタイルを追加・変更するときは、まず `CLAUDE.md` を読んでください。splice の共有構造と新しいスタイル追加の手順が書かれています。
