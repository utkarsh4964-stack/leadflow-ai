
import os

import httpx
from dotenv import load_dotenv

load_dotenv()

ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
API_VERSION = os.getenv("WHATSAPP_API_VERSION", "v25.0")


def send_whatsapp_message(to: str, message: str):
    if not ACCESS_TOKEN or not PHONE_NUMBER_ID:
        raise ValueError("WhatsApp credentials are missing from .env")

    url = (
        f"https://graph.facebook.com/"
        f"{API_VERSION}/{PHONE_NUMBER_ID}/messages"
    )

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {
            "body": message
        }
    }

    response = httpx.post(
        url,
        headers=headers,
        json=payload,
        timeout=30
    )

    if response.status_code >= 400:
        raise Exception(f"WhatsApp API error: {response.text}")

    return response.json()
