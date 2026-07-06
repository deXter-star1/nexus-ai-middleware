import os
from functools import lru_cache
from urllib.parse import parse_qs

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import Response
from twilio.rest import Client as TwilioClient

router = APIRouter()

TWILIO_WHATSAPP_NUMBER = "whatsapp:+14155238886"


@lru_cache(maxsize=1)
def get_twilio_client() -> TwilioClient:
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    if not account_sid or not auth_token:
        raise RuntimeError("TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN must be configured")
    return TwilioClient(account_sid, auth_token)


@router.get("/")
async def verify_webhook(
    hub_mode: str | None = Query(default=None, alias="hub.mode"),
    hub_verify_token: str | None = Query(default=None, alias="hub.verify_token"),
    hub_challenge: str | None = Query(default=None, alias="hub.challenge"),
) -> Response:
    verify_token = os.getenv("VERIFY_TOKEN")

    if hub_mode == "subscribe" and verify_token and hub_verify_token == verify_token:
        return Response(content=hub_challenge or "", media_type="text/plain")

    raise HTTPException(status_code=403, detail="Verification failed")


@router.post("/")
async def receive_message(request: Request) -> dict[str, str | bool]:
    try:
        print("POST /webhook received")

        form = await parse_twilio_form(request)
        message_text = form.get("Body", "").strip()
        sender_number = form.get("From", "").strip()

        if not message_text or not sender_number:
            raise HTTPException(status_code=400, detail="Missing Body or From in Twilio payload")

        print(f"Incoming message from {sender_number}: {message_text}")

        reply_text = f"Bot response: {message_text}"

        print(f"Gemini reply: {reply_text}")

        twilio_client = get_twilio_client()
        twilio_client.messages.create(
            from_=TWILIO_WHATSAPP_NUMBER,
            to=sender_number,
            body=reply_text,
        )

        return {"received": True, "reply": reply_text}
    except Exception as exc:
        print(f"POST /webhook error: {exc}")
        raise HTTPException(status_code=500, detail="Webhook processing failed") from exc


async def parse_twilio_form(request: Request) -> dict[str, str]:
    raw_body = await request.body()
    parsed = parse_qs(raw_body.decode("utf-8"), keep_blank_values=True)
    return {key: values[0] for key, values in parsed.items() if values}
