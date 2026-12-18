\# LeadFlow AI



AI-powered real estate lead management chatbot built with FastAPI, Telegram Bot API, and SQLite.



\## Overview



LeadFlow AI automates the initial interaction with real estate prospects, captures their requirements, and manages their journey through a simple CRM pipeline.



\## Features



\- Telegram chatbot integration using webhooks.

\- Automatic lead creation from incoming messages.

\- Duplicate lead prevention using unique identifiers.

\- Lead requirement and budget extraction.

\- Automated lead stage management:

&#x20; - New – Initial enquiry received.

&#x20; - Engaged – Prospect shares property requirements.

&#x20; - Booked – Prospect requests a visit or booking.

\- Automated booking confirmation messages.

\- SQLite database for persistent lead storage.

\- FastAPI backend with interactive Swagger documentation.



\## Tech Stack



\- \*\*Backend:\*\* Python, FastAPI

\- \*\*Database:\*\* SQLite, SQLAlchemy

\- \*\*Messaging:\*\* Telegram Bot API

\- \*\*HTTP Client:\*\* HTTPX

\- \*\*Server:\*\* Uvicorn

\- \*\*Configuration:\*\* Python dotenv



\## Architecture



Telegram User → Telegram Webhook → FastAPI Backend → Chatbot Logic → SQLite CRM → Telegram Response



The application receives incoming Telegram messages through a webhook, processes the message, updates the CRM database, and sends an automated response.



\## Project Structure



```text

leadflow-ai/

├── app/

│   ├── routes/

│   │   ├── leads.py

│   │   ├── chat.py

│   │   ├── telegram.py

│   │   ├── whatsapp.py

│   │   └── twilio.py

│   ├── main.py

│   ├── database.py

│   ├── models.py

│   └── whatsapp.py

├── .env

├── .gitignore

├── requirements.txt

└── README.md

```



\## Setup and Installation



\### 1. Clone the repository



```bash

git clone https://github.com/YOUR\_USERNAME/leadflow-ai.git

cd leadflow-ai

```



\### 2. Create and activate virtual environment



Windows:



```powershell

python -m venv venv

venv\\Scripts\\activate

```



\### 3. Install dependencies



```bash

pip install -r requirements.txt

```



\### 4. Configure environment variables



Create a `.env` file in the project root:



```env

TELEGRAM\_BOT\_TOKEN=your\_telegram\_bot\_token

```



Use your own Telegram bot token. Never commit credentials to GitHub.



\### 5. Start the application



```bash

uvicorn app.main:app --reload

```



\### 6. Open API documentation



Visit:



`http://127.0.0.1:8000/docs`



\## Telegram Webhook Setup



1\. Create a Telegram bot using BotFather.

2\. Run the FastAPI application.

3\. Expose the local server using a public HTTPS tunnelling service such as ngrok.

4\. Register the webhook URL:



`https://YOUR\_PUBLIC\_DOMAIN/telegram/webhook`



5\. Send a message to your Telegram bot to test the integration.



\## CRM Lead Stages



| Stage | Description |

|---|---|

| New | A new prospect sends an initial message. |

| Engaged | The prospect shares property requirements or budget. |

| Booked | The prospect requests a property visit or booking. |



\## API Endpoints



| Method | Endpoint | Purpose |

|---|---|---|

| GET | `/` | Home |

| GET | `/health` | Health check |

| GET | `/leads/` | Retrieve CRM leads |

| POST | `/leads/` | Create a lead |

| PATCH | `/leads/{lead\_id}/stage` | Update lead stage |

| POST | `/chat/` | Process chatbot messages |

| POST | `/telegram/webhook` | Receive Telegram messages |

| POST | `/whatsapp/test` | WhatsApp test endpoint |

| POST | `/twilio/webhook` | Twilio webhook |



\## Limitations and Future Improvements



\- The chatbot currently uses rule-based keyword matching rather than advanced natural language understanding.

\- SQLite is suitable for this prototype; PostgreSQL would be a better choice for production workloads.

\- WhatsApp-related routes are included, but the verified end-to-end messaging integration in this project is Telegram.

\- Future improvements include AI-based intent classification, appointment scheduling, CRM analytics, and production-grade deployment.



\## Security



API credentials are stored in environment variables and excluded from version control. The local database and virtual environment are also excluded through `.gitignore`.

