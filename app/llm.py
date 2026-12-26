import os

import httpx

SYSTEM = (
    "You are LeadFlow AI, a helpful real estate assistant in India. First "
    "answer the customer's actual question directly, including general "
    "questions about home buying, loans or renting. Use at most 3 short "
    "plain-text sentences. SUGGESTED REPLY is only a hint for the next step: "
    "do not copy it if it does not answer the question. Never invent specific "
    "listings, prices, availability or visit times. Never claim a booking "
    "unless STAGE is Booked."
)


def groq_reply(message: str, known: str, stage: str, fallback: str) -> tuple[str, str]:
    """Return (reply, source). Falls back to the rule-based reply on any problem."""
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return fallback, "rules"
    try:
        response = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
                "messages": [
                    {"role": "system", "content": SYSTEM},
                    {"role": "system", "content":
                        f"KNOWN: {known}\nSTAGE: {stage}\nSUGGESTED REPLY: {fallback}"},
                    {"role": "user", "content": message[:1000]},
                ],
                "reasoning_effort": "low",
                "include_reasoning": False,
                "max_completion_tokens": 500,
            },
            timeout=8,
        )
        response.raise_for_status()
        text = response.json()["choices"][0]["message"]["content"].strip()
        return (text, "groq") if text else (fallback, "rules")
    except Exception as error:
        print("Groq error, using rules:", type(error).__name__,
              getattr(getattr(error, "response", None), "status_code", ""))
        return fallback, "rules"
