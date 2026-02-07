from datetime import date, time, datetime, timedelta
from state import is_closed_day
from config import (
    OPENING_TIME,
    CLOSING_TIME,
    APPOINTMENT_DURATION_MINUTES,
    LUNCH_BREAK_START,
    LUNCH_BREAK_END,
)
from db.repo import get_booked_times_by_date


def _combine(d: date, t: time) -> datetime:
    return datetime.combine(d, t)


def _appointment_end(start_dt: datetime) -> datetime:
    return start_dt + timedelta(minutes=APPOINTMENT_DURATION_MINUTES)




def is_clinic_open(booking_date: date) -> bool:
    return not is_closed_day(booking_date.isoformat())



async def is_time_slot_available(
    booking_date: date,
    booking_time: time
) -> bool:
    """
    Check opening hours, lunch break, conflicts, and closing time.
    """

    start_dt = _combine(booking_date, booking_time)
    end_dt = _appointment_end(start_dt)

    opening_dt = _combine(booking_date, OPENING_TIME)
    closing_dt = _combine(booking_date, CLOSING_TIME)

    # Outside opening hours
    if start_dt < opening_dt or end_dt > closing_dt:
        return False

    # Lunch break
    lunch_start = _combine(booking_date, LUNCH_BREAK_START)
    lunch_end = _combine(booking_date, LUNCH_BREAK_END)

    if start_dt < lunch_end and lunch_start < end_dt:
        return False

    # Conflicts with existing bookings
    booked_times = await get_booked_times_by_date(booking_date)

    for existing_time in booked_times:
        existing_start = _combine(booking_date, existing_time)
        existing_end = _appointment_end(existing_start)

        if start_dt < existing_end and existing_start < end_dt:
            return False

    return True
