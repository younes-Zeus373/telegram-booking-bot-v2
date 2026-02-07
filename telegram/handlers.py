from datetime import datetime

from telegram.sender import send_message
from state import (
    get_step,
    start_booking,
    save_field,
    get_booking,
    set_step,
    clear_booking
)
from booking.service import try_create_booking
from admin.commands import handle_admin_command
from config import ADMIN_CHAT_ID
from faq.data import FAQ, CONTACT_TEXT


# -------------------------------------------------
# ENTRY POINT (called by FastAPI webhook)
# -------------------------------------------------

async def handle_update(update: dict):
    if "message" not in update:
        return

    message = update["message"]
    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()

    if not text:
        return

    await handle_message(chat_id, text)


# -------------------------------------------------
# MAIN HANDLER
# -------------------------------------------------

async def handle_message(chat_id: int, text: str):
    step = get_step(chat_id)

    # -------------------------
    # ADMIN COMMANDS
    # -------------------------

    if chat_id == ADMIN_CHAT_ID and text.startswith("/"):
        await handle_admin_command(chat_id, text)
        return

    # -------------------------
    # START
    # -------------------------

    if text == "/start":
        clear_booking(chat_id)
        await send_message(
            chat_id,
            "Welcome 👋\nI can help you book an appointment or answer common questions.",
            keyboard=[
                ["📅 Book appointment"],
                ["❓ FAQ"],
                ["📞 Contact direct"]
            ]
        )
        return

    # Prevent leaving booking flow
    if step and text in ["❓ FAQ", "📞 Contact direct"]:
        await send_message(chat_id, "⚠️ Please finish or cancel your current booking first.")
        return

    # -------------------------
    # BOOKING FLOW
    # -------------------------

    if text == "📅 Book appointment":
        start_booking(chat_id)
        await send_message(chat_id, "Please enter the date (YYYY-MM-DD):")
        return

    if step == "date":
        try:
            d = datetime.strptime(text, "%Y-%m-%d").date()
        except ValueError:
            await send_message(chat_id, "❌ Please enter a valid date (YYYY-MM-DD).")
            return

        save_field(chat_id, "date", d)
        set_step(chat_id, "time")
        await send_message(chat_id, "Enter the time (HH:MM):")
        return

    if step == "time":
        try:
            t = datetime.strptime(text, "%H:%M").time()
        except ValueError:
            await send_message(chat_id, "❌ Please enter a valid time (HH:MM).")
            return

        save_field(chat_id, "time", t)
        set_step(chat_id, "phone")
        await send_message(chat_id, "Enter your phone number (digits only):")
        return

    if step == "phone":
        if not text.isdigit():
            await send_message(chat_id, "❌ Please enter a valid phone number.")
            return

        save_field(chat_id, "phone", text)
        data = get_booking(chat_id)

        recap = (
            "📋 Please confirm your appointment:\n\n"
            f"📅 Date: {data['date']}\n"
            f"⏰ Time: {data['time']}\n"
            f"📞 Phone: {data['phone']}"
        )

        set_step(chat_id, "confirm")
        await send_message(chat_id, recap, keyboard=[["✅ Confirm"], ["❌ Cancel"]])
        return

    if step == "confirm" and text == "✅ Confirm":
        data = get_booking(chat_id)

        success = await try_create_booking(
            chat_id=chat_id,
            booking_date=data["date"],
            booking_time=data["time"],
            phone=data["phone"]
        )

        if success:
            await send_message(chat_id, "✅ Your appointment is confirmed!")
        else:
            await send_message(
                chat_id,
                "❌ This time slot is not available. Please try another date or time."
            )

        clear_booking(chat_id)
        return

    if step == "confirm" and text == "❌ Cancel":
        clear_booking(chat_id)
        await send_message(chat_id, "❌ Booking cancelled.")
        return

    # -------------------------
    # FAQ / CONTACT
    # -------------------------

    if text == "❓ FAQ":
        keyboard = [[q] for q in FAQ.keys()]
        keyboard.append(["⬅️ Back"])
        await send_message(chat_id, "Choose a question:", keyboard=keyboard)
        return

    if text in FAQ:
        await send_message(chat_id, FAQ[text])
        return

    if text == "📞 Contact direct":
        await send_message(chat_id, CONTACT_TEXT)
        return

    if text == "⬅️ Back":
        await send_message(
            chat_id,
            "How can we help you?",
            keyboard=[
                ["📅 Book appointment"],
                ["❓ FAQ"],
                ["📞 Contact direct"]
            ]
        )
        return

