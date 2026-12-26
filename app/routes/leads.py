
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Lead

router = APIRouter(prefix="/leads", tags=["CRM Leads"])


# Data accepted when creating a lead
class LeadCreate(BaseModel):
    name: str | None = None
    phone: str
    first_message: str
    requirement: str | None = None
    budget: str | None = None


# Data returned by our CRM
class LeadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str | None
    phone: str
    first_message: str
    requirement: str | None
    budget: str | None
    stage: str
    last_reply: str | None = None
    booking: str | None = None
    created_at: datetime | None = None


# Data accepted when updating a lead stage
class StageUpdate(BaseModel):
    stage: str


@router.post("/", response_model=LeadResponse)
def create_lead(data: LeadCreate, db: Session = Depends(get_db)):

    # Check whether this phone number already exists
    existing_lead = db.query(Lead).filter(
        Lead.phone == data.phone
    ).first()

    if existing_lead:
        return existing_lead

    new_lead = Lead(
        name=data.name,
        phone=data.phone,
        first_message=data.first_message,
        requirement=data.requirement,
        budget=data.budget,
        stage="New"
    )

    db.add(new_lead)

    try:
        db.commit()
        db.refresh(new_lead)
    except IntegrityError:
        db.rollback()
        existing_lead = db.query(Lead).filter(
            Lead.phone == data.phone
        ).first()

        if existing_lead:
            return existing_lead

        raise HTTPException(
            status_code=409,
            detail="Could not create lead"
        )

    return new_lead


@router.get("/", response_model=list[LeadResponse])
def get_leads(db: Session = Depends(get_db)):
    return db.query(Lead).order_by(Lead.id.desc()).all()


@router.patch("/{lead_id}/stage", response_model=LeadResponse)
def update_lead_stage(
    lead_id: int,
    data: StageUpdate,
    db: Session = Depends(get_db)
):
    allowed_stages = ["New", "Engaged", "Booked"]

    if data.stage not in allowed_stages:
        raise HTTPException(
            status_code=400,
            detail="Invalid stage. Use New, Engaged, or Booked."
        )

    lead = db.query(Lead).filter(Lead.id == lead_id).first()

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    lead.stage = data.stage
    db.commit()
    db.refresh(lead)

    return lead
