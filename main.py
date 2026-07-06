from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI

from routers.webhook import router as webhook_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dotenv()
    yield


app = FastAPI(title="Nexus", version="1.0.0", lifespan=lifespan)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "nexus"}


app.include_router(webhook_router, prefix="/webhook")
