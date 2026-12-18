
from urllib.parse import parse_qs
from xml.sax.saxutils import escape

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.routes.chat import ChatRequest, chat

router = APIRouter(prefix="/twilio", tags=["Twilio WhatsApp"])


@router.post("/webhook")
async def receive_twilio_message(
    request: Request,
    db: Session = Depends(get_db)
):
    body = await request.body()
    data = parse_qs(body.decode("utf-8"))

    sender = data.get("From", [""])[0]
    message = data.get("Body", [""])[0]
    name = data.get("ProfileName", [None])[0]

    if not sender or not message:
        return Response(
            content="<Response></Response>",
            media_type="application/xml"
        )

    phone = sender.replace("whatsapp:", "").replace("+", "").strip()

    try:
        result = chat(
            ChatRequest(
                phone=phone,
                message=message,
                name=name
            ),
            db
        )

        reply = escape(result.reply)

        twiml = (
            "<?xml version=\"1.0\" encoding=\"UTF-8\"?>"
            f"<Response><Message>{reply}</Message></Response>"
        )

        return Response(
            content=twiml,
            media_type="application/xml"
        )

    except Exception as error:
        print("Twilio webhook error:", error)
        return Response(
            content="<Response></Response>",
            media_type="text/xml",
            status_code=200
        )
