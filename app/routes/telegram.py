
import os
import httpx

from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.routes.chat import ChatRequest, chat

router = APIRouter(
    prefix="/telegram",
    tags=["Telegram Bot"]
)


@router.post("/webhook")
def telegram_webhook(
    data: dict,
    db: Session = Depends(get_db)
):
    try:
        message_data = data.get("message", {})
        sender = message_data.get("from", {})
        chat_info = message_data.get("chat", {})

        message = message_data.get("text", "").strip()
        user_id = sender.get("id")
        chat_id = chat_info.get("id")

        if not message or not user_id or not chat_id:
            return PlainTextResponse("Ignored")

        name = sender.get("first_name", "Telegram User")

        # Use a unique Telegram identifier for CRM deduplication.
        phone = f"telegram_{user_id}"

        result = chat(
            ChatRequest(
                phone=phone,
                message=message,
                name=name
            ),
            db
        )

        token = os.getenv("TELEGRAM_BOT_TOKEN")

        if not token:
            raise ValueError("Telegram token missing from .env")

        response = httpx.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": result.reply
            },
            timeout=20
        )

        response.raise_for_status()

        return PlainTextResponse("OK")

    except Exception as error:
        # Log the type only: httpx errors contain the bot token in the URL.
        # Reply 200 so Telegram does not keep resending the same update.
        print("Telegram webhook error:", type(error).__name__)
        return PlainTextResponse("Error")
