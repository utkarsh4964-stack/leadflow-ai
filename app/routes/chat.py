
import os
import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.listings import ASKS, suggest
from app.llm import groq_reply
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
    source: str = "rules"


BOOKING = re.compile(
    r"\bsite visit\b|^\s*book(ing)?\W*$"
    r"|\b(want to|like to|wanna|please|let's|lets) (book|schedule|finali[sz]e)\b"
    r"|\b(book|schedule|arrange|finali[sz]e|confirm)\b[^.?!]{0,20}"
    r"\b(visit|flat|property|apartment|villa|house|it|this)\b"
)
NEGATED = re.compile(
    r"\b(not|don't|dont|never|cancel)\b[^.?!,]{0,25}\b(book|booking|visit|schedule)"
)
LOCATIONS = ["greater noida", "noida", "ghaziabad", "faridabad",
             "gurugram", "gurgaon", "delhi"]


BOOK_CALL = re.compile(
    r"\bbook\b[^.?!]{0,30}\b(call|meeting|demo|zoom|meet|appointment|product|visit|slot)\b"
    r"|\b(schedule|arrange|set up)\b[^.?!]{0,30}\b(call|meeting|demo|zoom|appointment)\b"
)
YES = re.compile(r"^\s*(yes|yeah|yep|sure|ok|okay|haan)( please)?\W*$")


def is_booking_request(message: str) -> bool:
    text = message.lower().replace("\u2019", "'")
    return bool(BOOKING.search(text) or BOOK_CALL.search(text)) and not NEGATED.search(text)


def extract_budget(message: str) -> str | None:
    match = re.search(
        r"(?:₹\s*)?\d+(?:\.\d+)?\s*(?:lakhs?|lacs?|crores?|cr|l|k|thousand)\b",
        message.lower().replace(",", "")
    )
    return match.group(0) if match else None


def extract_details(text: str) -> dict:
    text = text.lower()
    found = {}
    bhk = re.search(r"\b(\d)\s*(?:bhk|bedrooms?)\b", text)
    if bhk:
        found["bhk"] = f"{bhk.group(1)} BHK"
    kind = re.search(r"\b(apartment|flat|villa|house|plot)s?\b", text)
    if kind:
        found["type"] = kind.group(1)
    for place in LOCATIONS:
        if re.search(rf"\b{place}\b", text):
            found["location"] = place.title()
            break
    intent = re.search(r"\b(buy|buying|purchase|rent|renting)\b", text)
    if intent:
        found["intent"] = "rent" if intent.group(1).startswith("rent") else "buy"
    return found


def next_question(details: dict, budget: str | None) -> str:
    if "intent" not in details:
        return "Are you looking to buy or rent?"
    if "location" not in details:
        return "Which location do you prefer?"
    if "bhk" not in details and details.get("type") != "plot":
        return "How many bedrooms (BHK) do you need?"
    if not budget:
        return "What is your budget?"
    return "Would you like to book a site visit?"


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    phone = request.phone.strip()
    message = request.message.strip()

    if not phone or not message:
        raise HTTPException(
            status_code=400, detail="Phone number and message are required."
        )

    lead = db.query(Lead).filter(Lead.phone == phone).first()
    is_new_lead = lead is None

    # Save every new enquiry
    if is_new_lead:
        lead = Lead(name=request.name, phone=phone,
                    first_message=message, stage="New")
        db.add(lead)
        try:
            db.commit()
        except IntegrityError:  # two first messages arrived together
            db.rollback()
            lead = db.query(Lead).filter(Lead.phone == phone).one()
            is_new_lead = False

    lead.last_reply = message

    # Merge new details into what we already know
    budget = extract_budget(message)
    if budget:
        lead.budget = budget

    new_details = extract_details(message)
    details = {**extract_details(lead.requirement or ""), **new_details}
    if details:
        lead.requirement = ", ".join(details.values())

    said_yes = bool(YES.match(message.lower())) and next_question(
        details, lead.budget).endswith("site visit?")

    if is_booking_request(message) or said_yes:
        lead.booking = message
        lead.stage = "Booked"
        reply = (
            "Thank you! Your booking request has been received. "
            "Our property team will contact you shortly to confirm your visit."
        )
        if os.getenv("MEETING_LINK"):
            reply += f" Meeting link: {os.getenv('MEETING_LINK')}"
    elif lead.stage == "Booked":
        reply = "Noted. Our team will contact you shortly about your booking."
    else:
        if budget or new_details:
            lead.stage = "Engaged"
        greeting = (
            "Hello! Welcome to LeadFlow AI. " if is_new_lead
            else "Thanks, noted. " if budget or new_details
            else "Sorry, I didn't catch that. "
        )
        reply = greeting + next_question(details, lead.budget)

    db.commit()
    db.refresh(lead)

    known = f"{lead.requirement or 'nothing yet'}; budget: {lead.budget or 'unknown'}"
    if lead.booking == message:  # confirmation is fixed text, never rewritten
        source = "rules"
    elif ASKS.search(message.lower()):
        reply, source = suggest(details, lead.budget), "rules"
    else:
        reply, source = groq_reply(message, known, lead.stage, reply)

    return ChatResponse(reply=reply, lead_id=lead.id,
                        stage=lead.stage, source=source)
