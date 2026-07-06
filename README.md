# Nexus

Nexus is an AI middleware service that connects WhatsApp messages to business AI.

It receives WhatsApp webhook events, sends incoming messages to OpenAI, and replies to the sender through Twilio WhatsApp.

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your environment file:

```bash
cp .env.example .env
```

Fill in `.env`:

```bash
VERIFY_TOKEN=
OPENAI_API_KEY=
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
```

## Run

```bash
uvicorn main:app --reload
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

## Webhook URL

Use this webhook URL with ngrok or your public HTTPS host:

```text
https://your-ngrok-url/webhook/
```
