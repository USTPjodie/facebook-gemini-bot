from fastapi import FastAPI, Request
import requests
import os

app = FastAPI()

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

@app.get("/webhook")
async def verify_webhook(mode: str = None, verify_token: str = None, challenge: str = None):
    if verify_token == VERIFY_TOKEN:
        return int(challenge)
    return "Verification failed"

@app.post("/webhook")
async def webhook(request: Request):
    data = await request.json()

    if "entry" in data:
        for entry in data["entry"]:
            for msg in entry["messaging"]:
                if "message" in msg and "text" in msg["message"]:
                    user_message = msg["message"]["text"]
                    sender_id = msg["sender"]["id"]

                    # Send to Gemini
                    gemini_response = requests.post(
                        f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}",
                        json={
                            "contents": [{
                                "parts": [{"text": user_message}]
                            }]
                        }
                    )

                    reply_text = gemini_response.json()["candidates"][0]["content"]["parts"][0]["text"]

                    # Send back to Facebook
                    requests.post(
                        f"https://graph.facebook.com/v18.0/me/messages",
                        params={"access_token": PAGE_ACCESS_TOKEN},
                        json={
                            "recipient": {"id": sender_id},
                            "message": {"text": reply_text}
                        }
                    )

    return {"status": "ok"}