import csv
import io
from datetime import date,datetime

from state import (
    add_closed_day,
    remove_closed_day,
    get_closed_days
)

from telegram.sender import send_document,send_message
from state import (
    set_admin_bookings,
    get_admin_bookings,
    clear_admin_bookings
)
from db.repo import (
    get_bookings_with_id_by_date,
    delete_booking_by_id
)


async def handle_admin_command(chat_id: int, text: str):
    # -------------------------
    # /bookings
    # -------------------------

    if text.startswith("/bookings"):
        parts = text.split()

        target_date = (
            date.today()
            if len(parts) == 1
            else date.fromisoformat(parts[1])
        )

        bookings = await get_bookings_with_id_by_date(target_date)

        if not bookings:
            send_message(chat_id, "No bookings found.")
            return

        msg = f"📋 Bookings for {target_date}:\n\n"
        indexed = []

        for i, b in enumerate(bookings, start=1):
            booking_id, _, t, phone = b
            msg += f"{i}. ⏰ {t} — 📞 {phone}\n"
            indexed.append(booking_id)

        set_admin_bookings(chat_id, indexed)
        send_message(chat_id, msg)
        return

    # -------------------------
    # /delete
    # -------------------------

    if text.startswith("/delete"):
        parts = text.split()

        if len(parts) != 2 or not parts[1].isdigit():
            send_message(chat_id, "❌ Usage: /delete NUMBER")
            return

        index = int(parts[1]) - 1
        bookings = get_admin_bookings(chat_id)

        if not bookings or index < 0 or index >= len(bookings):
            send_message(chat_id, "❌ Invalid booking number.")
            return

        await delete_booking_by_id(bookings[index])
        clear_admin_bookings(chat_id)
        send_message(chat_id, "🗑️ Booking deleted.")
        return

    # -------------------------
    # /export (PRO)
    # -------------------------

    if text.startswith("/export"):
        parts = text.split()

        export_date = (
            date.today()
            if len(parts) == 1
            else date.fromisoformat(parts[1])
        )

        bookings = await get_bookings_with_id_by_date(export_date)

        if not bookings:
            send_message(chat_id, "No bookings to export.")
            return

        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(["time", "phone"])
        for _, _, t, phone in bookings:
            writer.writerow([t, phone])

        output.seek(0)

        filename = f"bookings_{export_date}.csv"

        send_document(
            chat_id=chat_id,
            file=output.getvalue().encode(),
            filename=filename,
            caption=f"📎 Appointments for {export_date}"
        )
        return



    # -------------------------
    # /close YYYY-MM-DD
    # -------------------------

    if text.startswith("/close"):
        parts = text.split()

        if len(parts) != 2:
            send_message(chat_id, "❌ Usage: /close YYYY-MM-DD")
            return

        try:
            d = datetime.strptime(parts[1], "%Y-%m-%d").date()
        except ValueError:
            send_message(chat_id, "❌ Invalid date format.")
            return

        add_closed_day(d.isoformat())
        send_message(chat_id, f"🔒 {d} is now closed.")
        return

    # -------------------------
    # /open YYYY-MM-DD
    # -------------------------

    if text.startswith("/open"):
        parts = text.split()

        if len(parts) != 2:
            send_message(chat_id, "❌ Usage: /open YYYY-MM-DD")
            return

        remove_closed_day(parts[1])
        send_message(chat_id, f"🔓 {parts[1]} is now open.")
        return

    # -------------------------
    # /closed
    # -------------------------

    if text == "/closed":
        days = get_closed_days()

        if not days:
            send_message(chat_id, "✅ No closed days.")
            return

        msg = "🚫 Closed days:\n\n"
        for d in days:
            msg += f"- {d}\n"

        send_message(chat_id, msg)
        return

