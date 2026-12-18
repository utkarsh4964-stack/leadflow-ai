
import os
import httpx

from fastapi import APIRouter, Depends, Request
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.routes.chat import ChatRequest, chat

router = APIRouter(
    prefix="/telegram",
    tags=["Telegram Bot"]
)


@router.post("/webhook")
async def telegram_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    try:
        data = await request.json()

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
        print("Telegram webhook error:", error)
        return PlainTextResponse("Error", status_code=500)
