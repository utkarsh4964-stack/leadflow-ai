
from sqlalchemy import Column, Integer, String, Text, DateTime, func
from app.database import Base


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=True)

    phone = Column(String(20), unique=True, index=True, nullable=False)

    first_message = Column(Text, nullable=False)

    requirement = Column(String(200), nullable=True)

    budget = Column(String(100), nullable=True)

    last_reply = Column(Text, nullable=True)  # prospect's latest message

    booking = Column(Text, nullable=True)  # what they asked to book, and when

    stage = Column(String(20), default="New", nullable=False)

    created_at = Column(DateTime, server_default=func.now())

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now()
    )
