from fastapi import FastAPI
from contextlib import asynccontextmanager

from db.connection import connect, disconnect
from db.models import create_tables
from telegram.handlers import handle_update


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect()
    await create_tables()
    print("✅ Database connected and tables ready")

    yield

    # Shutdown
    await disconnect()
    print("🛑 Database disconnected")


app = FastAPI(lifespan=lifespan)


@app.post("/webhook")
async def telegram_webhook(update: dict):
    await handle_update(update)
    return {"ok": True}
