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