
import re

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Lead

router = APIRouter(prefix="/chat", tags=["AI Chatbot"])


class ChatRequest(BaseModel):
    phone: str
    message: str
    name: str | None = None


class ChatResponse(BaseModel):
    reply: str
    lead_id: int
    stage: str


def is_booking_request(message: str) -> bool:
    keywords = [
        "book", "booking", "schedule a visit",
        "site visit", "finalize", "confirm the property"
    ]
    return any(word in message.lower() for word in keywords)


def has_useful_details(message: str) -> bool:
    keywords = [
        "bhk", "budget", "lakh", "crore",
        "apartment", "flat", "villa", "house",
        "noida", "delhi", "gurgaon", "greater noida",
        "bedroom", "property"
    ]
    return any(word in message.lower() for word in keywords)


def extract_budget(message: str) -> str | None:
    match = re.search(
        r"₹?\s*\d+(?:\.\d+)?\s*(?:lakh|lakhs|lac|crore|crores|cr)",
        message.lower()
    )
    return match.group(0) if match else None


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):

    phone = request.phone.strip()
    message = request.message.strip()

    if not phone or not message:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=400,
            detail="Phone number and message are required."
        )

    # Find existing customer
    lead = db.query(Lead).filter(Lead.phone == phone).first()

    is_new_lead = lead is None

    # Automatically save every new enquiry
    if is_new_lead:
        lead = Lead(
            name=request.name,
            phone=phone,
            first_message=message,
            stage="New"
        )
        db.add(lead)
        db.commit()
        db.refresh(lead)

    # Extract useful information
    budget = extract_budget(message)

    if budget:
        lead.budget = budget

    if has_useful_details(message):
        lead.requirement = message

    # Update stage based on customer intent
    if is_booking_request(message):
        lead.stage = "Booked"

        reply = (
            "Thank you! Your booking request has been received. "
            "Our property team will contact you shortly to confirm "
            "the details of your visit."
        )

    elif not is_new_lead and has_useful_details(message):
        if lead.stage != "Booked":
            lead.stage = "Engaged"

        reply = (
            "Thanks for sharing your requirements! "
            "Could you tell me a little more about your preferred "
            "location and budget so I can help you find a suitable property?"
        )

    elif not is_new_lead:
        if lead.stage == "Booked":
            reply = (
                "Your booking request has been received. "
                "Our team will contact you shortly."
            )
        else:
            reply = (
                "Thanks for getting in touch! "
                "Are you looking to buy or rent a property? "
                "What is your preferred budget?"
            )

    else:
        reply = (
            "Hello! Welcome to LeadFlow AI. "
            "I'd be happy to help you find a property. "
            "Are you looking to buy or rent, and what is your preferred budget?"
        )

    db.commit()
    db.refresh(lead)

    return ChatResponse(
        reply=reply,
        lead_id=lead.id,
        stage=lead.stage
    )
