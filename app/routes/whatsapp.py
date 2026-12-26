from fastapi import Request, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.routes.chat import chat, ChatRequest
from app.whatsapp import send_whatsapp_message
import os
import httpx

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

from app.whatsapp import ACCESS_TOKEN, PHONE_NUMBER_ID

router = APIRouter(prefix="/whatsapp", tags=["WhatsApp"])


class WhatsAppTestRequest(BaseModel):
    recipient: str


@router.get("/webhook")
def verify_webhook(
    mode: str | None = Query(default=None, alias="hub.mode"),
    verify_token: str | None = Query(default=None, alias="hub.verify_token"),
    challenge: str | None = Query(default=None, alias="hub.challenge")
):
    expected_token = os.getenv("WHATSAPP_VERIFY_TOKEN")

    if expected_token and mode == "subscribe" and verify_token == expected_token and challenge:
        return PlainTextResponse(challenge)

    raise HTTPException(status_code=403, detail="Webhook verification failed")


@router.post("/test")
def test_whatsapp(data: WhatsAppTestRequest):
    if os.getenv("ENABLE_WHATSAPP_TEST") != "1":
        raise HTTPException(status_code=404, detail="Not found")

    if not ACCESS_TOKEN or not PHONE_NUMBER_ID:
        raise HTTPException(
            status_code=500,
            detail="WhatsApp credentials missing"
        )

    url = (
        f"https://graph.facebook.com/v25.0/"
        f"{PHONE_NUMBER_ID}/messages"
    )

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": data.recipient,
        "type": "template",
        "template": {
            "name": "hello_world",
            "language": {"code": "en_US"}
        }
    }

    try:
        response = httpx.post(
            url,
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()

        return {
            "status": "success",
            "message": "WhatsApp test message accepted by Meta",
            "details": response.json()
        }

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=error.response.status_code,
            detail=error.response.text
        )
    except httpx.RequestError as error:
        raise HTTPException(status_code=502, detail=str(error))

@router.post("/webhook")
async def receive_whatsapp_message(
    request: Request,
    db: Session = Depends(get_db)
):
    payload = await request.json()

    try:
        value = payload["entry"][0]["changes"][0]["value"]

        # Ignore delivery/read status notifications
        messages = value.get("messages", [])

        if not messages:
            return {"status": "ignored"}

        incoming = messages[0]

        phone = incoming["from"]
        message = incoming.get("text", {}).get("body", "")

        if not message:
            return {"status": "ignored"}

        # Get sender's WhatsApp profile name, if available
        contacts = value.get("contacts", [])
        name = None

        if contacts:
            name = contacts[0].get("profile", {}).get("name")

        # Process message using our existing chatbot logic
        result = chat(
            ChatRequest(
                phone=phone,
                message=message,
                name=name
            ),
            db
        )

        # Send chatbot reply back through WhatsApp
        send_whatsapp_message(
            to=phone,
            message=result.reply
        )

        return {
            "status": "success",
            "lead_id": result.lead_id,
            "stage": result.stage
        }

    except Exception as error:
        print("WhatsApp webhook error:", str(error))
        raise HTTPException(
            status_code=500,
            detail="Could not process WhatsApp message"
        )
