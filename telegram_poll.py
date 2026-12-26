"""Fetches Telegram messages and hands them to the local server (no ngrok needed)."""
import os
import time

import httpx
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    raise SystemExit("Add TELEGRAM_BOT_TOKEN to .env")

API = f"https://api.telegram.org/bot{TOKEN}"
LOCAL = "http://127.0.0.1:8000/telegram/webhook"

result = httpx.post(f"{API}/deleteWebhook", timeout=20).json()
if not result.get("ok"):
    raise SystemExit(f"Telegram rejected the token: {result.get('description')}")
print("Bot is listening. Press Ctrl+C to stop.")

offset = 0
while True:
    try:
        updates = httpx.get(f"{API}/getUpdates",
                            params={"offset": offset, "timeout": 25},
                            timeout=35).json()["result"]
        for update in updates:
            httpx.post(LOCAL, json=update, timeout=40).raise_for_status()
            offset = update["update_id"] + 1
            print("Message handled")
    except Exception as error:
        # Type only: the full error can contain the bot token.
        print("Retrying after", type(error).__name__)
        time.sleep(3)
