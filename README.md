# LeadFlow AI

**An AI-powered real estate lead management chatbot built with FastAPI, Telegram Bot API, and SQLite.**

LeadFlow AI automates the initial interaction with real estate prospects, captures their property requirements, and manages their journey through a simple CRM pipeline.

## Overview

LeadFlow AI helps real estate teams automate lead collection and follow-ups. When a prospect sends a message through Telegram, the application processes the message, creates or updates their CRM record, extracts relevant property information, and automatically manages their lead stage.

## Features

- **Telegram chatbot integration** using Telegram Bot API and webhooks.
- **Automatic lead creation** from incoming messages.
- **Duplicate lead prevention** using unique identifiers.
- **Requirement extraction** to capture property preferences.
- **Budget extraction** from prospect messages.
- **Automated CRM stage management**:
  - `New` – Initial enquiry received.
  - `Engaged` – Prospect shares property requirements or budget.
  - `Booked` – Prospect requests a property visit or booking.
- **Automated booking confirmation** messages.
- **Persistent lead storage** using SQLite.
- **REST API endpoints** for lead management.
- **Interactive API documentation** through FastAPI Swagger UI.

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Messaging | Telegram Bot API |
| HTTP Client | HTTPX |
| Server | Uvicorn |
| Configuration | Python-dotenv |

## System Architecture

```text
Telegram User
      |
      v
Telegram Bot API
      |
      v
Telegram Webhook
      |
      v
FastAPI Backend
      |
      v
Chatbot Logic
      |
      v
SQLite CRM Database
      |
      v
Automated Telegram Response
```

The application receives incoming Telegram messages through a webhook, processes the message using chatbot logic, creates or updates the corresponding CRM record, and sends an automated response.

## Project Structure

```text
leadflow-ai/
│
├── app/
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── leads.py
│   │   ├── chat.py
│   │   ├── telegram.py
│   │   ├── whatsapp.py
│   │   └── twilio.py
│   │
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── whatsapp.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/utkarsh4964-stack/leadflow-ai.git
cd leadflow-ai
```

### 2. Create a virtual environment

**Windows:**

```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the root directory:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
```

Replace the placeholder with your own Telegram bot token obtained through BotFather.

**Important:** Never upload your `.env` file, bot token, or other credentials to GitHub.

### 5. Start the FastAPI application

```bash
uvicorn app.main:app --reload
```

The application will run locally at:

```text
http://127.0.0.1:8000
```

### 6. Access API documentation

Open the following URL in your browser:

```text
http://127.0.0.1:8000/docs
```

Browser chat demo with live CRM table: `http://127.0.0.1:8000/demo`

Run tests: `python -m pytest`

**LLM replies (optional):** add `GROQ_API_KEY=...` to `.env`. Groq writes the reply; rules still extract details and set the CRM stage, and take over if the API fails.

## Telegram Webhook Configuration

To connect the Telegram bot to the application:

1. Create a Telegram bot using [BotFather](https://t.me/BotFather).
2. Start the FastAPI application.
3. Expose the local server using a public HTTPS tunnelling service such as ngrok.
4. Register the webhook URL with Telegram:

```text
https://YOUR_PUBLIC_DOMAIN/telegram/webhook
```

5. Send a message to your Telegram bot to test the integration.

## CRM Lead Management

LeadFlow AI automatically manages prospects through three stages:

| Stage | Description |
|---|---|
| New | A prospect sends an initial message. |
| Engaged | A prospect shares property requirements or budget. |
| Booked | A prospect requests a property visit or booking. |

The application updates the existing lead record as the conversation progresses, rather than creating a new record for every message.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Home |
| GET | `/health` | Health check |
| GET | `/leads/` | Retrieve CRM leads |
| POST | `/leads/` | Create a lead |
| PATCH | `/leads/{lead_id}/stage` | Update lead stage |
| POST | `/chat/` | Process chatbot messages |
| POST | `/telegram/webhook` | Receive Telegram messages |
| GET | `/whatsapp/webhook` | WhatsApp webhook verification |
| POST | `/whatsapp/webhook` | Receive WhatsApp webhook events |
| POST | `/whatsapp/test` | WhatsApp test endpoint |
| POST | `/twilio/webhook` | Twilio webhook |

## Limitations and Future Improvements

- The current chatbot uses rules for detail extraction and CRM stages; the LLM only writes replies.
- SQLite is suitable for this prototype; PostgreSQL would be more appropriate for production-scale workloads.
- Telegram is the verified end-to-end messaging integration. WhatsApp-related routes are included, but a complete WhatsApp messaging workflow has not been verified.
- Future improvements include:
  - AI-based intent classification.
  - Automated appointment scheduling.
  - CRM analytics and reporting.
  - Multi-agent conversational workflows.
  - Production deployment and scalability improvements.

## Security

- API credentials are stored in environment variables.
- The `.env` file is excluded from version control.
- The local SQLite database and virtual environment are excluded through `.gitignore`.
- No API keys or private credentials should be committed to the repository.

---

**Built with Python, FastAPI, and Telegram Bot API.**
