import os
import tempfile

os.environ["GROQ_API_KEY"] = ""  # tests never call the real API
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.routes.chat import is_booking_request  # noqa: E402

client = TestClient(app)


def say(phone, message):
    return client.post("/chat/", json={"phone": phone, "message": message}).json()


def test_full_journey():
    assert say("1", "hi")["stage"] == "New"
    assert say("1", "I want to buy a 2 BHK in Greater Noida")["stage"] == "Engaged"
    assert "site visit" in say("1", "80 lakh")["reply"]
    assert say("1", "book a site visit")["stage"] == "Booked"
    assert say("1", "thanks")["stage"] == "Booked"
    leads = client.get("/leads/").json()
    assert len(leads) == 1
    assert leads[0]["requirement"] == "2 BHK, Greater Noida, buy"
    assert leads[0]["budget"] == "80 lakh"


def test_booking_intent():
    for yes in ["I want to book", "schedule a visit", "please book it"]:
        assert is_booking_request(yes), yes
    for no in ["I found you on facebook", "I don't want to book yet",
               "what is the booking amount?"]:
        assert not is_booking_request(no), no
