from datetime import date, time, datetime

from booking.availability import (
    is_clinic_open,
    is_time_slot_available
)
from db.repo import create_booking


async def try_create_booking(
    chat_id: int,
    booking_date: date,
    booking_time: time,
    phone: str
) -> bool:

    now = datetime.now()

    # Date must be today or future
    if booking_date < now.date():
        return False

    # If today, time must be in the future
    if booking_date == now.date() and booking_time <= now.time():
        return False

    # Clinic closed this day
    if not is_clinic_open(booking_date):
        return False

    # Slot availability (hours, lunch, conflicts)
    if not await is_time_slot_available(booking_date, booking_time):
        return False

    return await create_booking(
        chat_id=chat_id,
        booking_date=booking_date,
        booking_time=booking_time,
        phone=phone
    )
