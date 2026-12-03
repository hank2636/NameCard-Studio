import os
import smtplib
import sys
from email.message import EmailMessage


def _mask(addr):
    addr = addr or ""
    if "@" not in addr:
        return "***"
    user, domain = addr.split("@", 1)
    return user[:2] + "***@" + domain


def send_otp(to, code):
    user = os.environ.get("GMAIL_USER", "")
    pwd = os.environ.get("GMAIL_APP_PASSWORD", "")

    if not user or not pwd:
        print(f"[DEV-OTP] {to} -> {code}", flush=True)
        return

    msg = EmailMessage()
    msg["Subject"] = "名片後台登入碼"
    msg["From"] = user
    msg["To"] = to
    msg.set_content(f"登入碼：{code}\n\n10 分鐘內有效。")

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(user, pwd)
            smtp.send_message(msg)
    except Exception as e:
        print(f"[MAILER-ERROR] 寄送 OTP 失敗 to={_mask(to)}: {e}", file=sys.stderr, flush=True)
