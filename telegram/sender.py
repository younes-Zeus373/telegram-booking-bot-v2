import requests
from config import BOT_TOKEN
import httpx

BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

async def send_message(chat_id: int, text: str, keyboard=None):
    payload = {
        "chat_id": chat_id,
        "text": text
    }

    if keyboard:
        payload["reply_markup"] = {
            "keyboard": keyboard,
            "resize_keyboard": True
        }

    async with httpx.AsyncClient() as client:
        await client.post(f"{BASE_URL}/sendMessage", json=payload)



def send_document(chat_id: int,
                  file: bytes,
                  filename: str,
                  caption: str | None = None) -> None:

    files = {
        "document": (filename, file)
    }

    data = {
        "chat_id": chat_id
    }

    if caption:
        data["caption"] = caption

    requests.post(
        f"{BASE_URL}/sendDocument",
        data=data,
        files=files
    )