from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from fastapi.responses import FileResponse

from app.database import Base, engine
from app import models  # noqa: F401  (registers the tables)
from app.routes.whatsapp import router as whatsapp_router
from app.routes.chat import router as chat_router
from fastapi import FastAPI
from app.routes.leads import router as leads_router
from app.routes.twilio import router as twilio_router
from app.routes.telegram import router as telegram_router

app = FastAPI(
    title="LeadFlow AI",
    description="AI-powered real estate lead management chatbot",
    version="1.0.0"
)


Base.metadata.create_all(bind=engine)


@app.get("/demo", include_in_schema=False)
def demo():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/")
def home():
    return {
        "message": "Welcome to LeadFlow AI!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Register CRM endpoints
app.include_router(leads_router)
app.include_router(chat_router)
app.include_router(whatsapp_router)
app.include_router(twilio_router)
app.include_router(telegram_router)


@app.get("/crm", include_in_schema=False)
def crm():
    return FileResponse(Path(__file__).parent / "static" / "crm.html")
