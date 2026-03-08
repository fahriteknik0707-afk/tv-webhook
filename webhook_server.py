#!/usr/bin/env python3
"""
TradingView Webhook → Telegram Bot
TradingView alert gelince Telegram'a iletir
"""

from flask import Flask, request
import requests
import os

app = Flask(__name__)

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "BURAYA_TOKEN")
TELEGRAM_CHAT_ID   = os.environ.get("TELEGRAM_CHAT_ID",   "BURAYA_CHAT_ID")

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    requests.post(url, json={
        "chat_id": TELEGRAM_CHAT_ID,
        "text": msg,
        "parse_mode": "HTML"
    }, timeout=10)

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True)
    text = request.data.decode("utf-8")

    if data:
        symbol   = data.get("symbol", "")
        signal   = data.get("signal", "")
        price    = data.get("price", "")
        interval = data.get("interval", "15M")
    else:
        # Düz metin gelirse
        symbol   = text
        signal   = ""
        price    = ""
        interval = "15M"

    if "long" in signal.lower() or "long" in text.lower():
        emoji = "🟢"
        yon   = "⬆️ YUKARI"
        sig   = "LONG"
    elif "short" in signal.lower() or "short" in text.lower():
        emoji = "🔴"
        yon   = "⬇️ AŞAĞI"
        sig   = "SHORT"
    else:
        emoji = "📊"
        yon   = ""
        sig   = signal or text

    from datetime import datetime
    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    msg = (
        f"{emoji} <b>{sig} SİNYALİ</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📌 <b>Coin:</b> {symbol}\n"
        f"💰 <b>Fiyat:</b> {price}\n"
        f"📈 <b>Yön:</b> {yon}\n"
        f"⏱ <b>Zaman:</b> {interval}\n"
        f"📊 <b>İndikatör:</b> TRF + SALMA v3.0\n"
        f"🕐 <b>Saat:</b> {now}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"⚠️ <i>Yatırım tavsiyesi değildir.</i>"
    )

    send_telegram(msg)
    return "OK", 200

@app.route("/")
def index():
    return "TradingView Webhook Server Çalışıyor! ✅", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
