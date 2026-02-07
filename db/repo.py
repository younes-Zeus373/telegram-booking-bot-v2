from datetime import date as date_type, time as time_type
from typing import List

import asyncpg
from db.connection import get_pool


# -------------------------
# INTERNAL HELPERS
# -------------------------

async def _get_bookings_by_date(
    booking_date: date_type,
    with_id: bool
):
    pool = get_pool()

    fields = (
        "id, booking_date, booking_time, phone"
        if with_id
        else "booking_date, booking_time, phone"
    )

    async with pool.acquire() as conn:
        rows = await conn.fetch(
            f"""
            SELECT {fields}
            FROM bookings
            WHERE booking_date = $1
            ORDER BY booking_time
            """,
            booking_date
        )

    return rows


# -------------------------
# CREATE
# -------------------------

async def create_booking(
    chat_id: int,
    booking_date: date_type,
    booking_time: time_type,
    phone: str
                        ) -> bool:
    
    pool = get_pool()

    async with pool.acquire() as conn:
        try:
            await conn.execute(
                """
                INSERT INTO bookings (chat_id, booking_date, booking_time, phone)
                VALUES ($1, $2, $3, $4)
                """,
                chat_id,
                booking_date,
                booking_time,
                phone
            )
        except asyncpg.UniqueViolationError:
            # Slot already taken
            return False

    return True


# -------------------------
# READ
# -------------------------

async def get_bookings_by_date(booking_date: date_type):
    """
    Used for simple display (patient / listing).
    """
    return await _get_bookings_by_date(booking_date, with_id=False)


async def get_bookings_with_id_by_date(booking_date: date_type):
    """
    Used for admin actions (delete / export).
    """
    return await _get_bookings_by_date(booking_date, with_id=True)


async def get_booked_times_by_date(booking_date: date_type) -> List[time_type]:
    pool = get_pool()

    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT booking_time
            FROM bookings
            WHERE booking_date = $1
            """,
            booking_date
        )

    return [row["booking_time"] for row in rows]


async def get_all_bookings():
    pool = get_pool()

    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT booking_date, booking_time, phone
            FROM bookings
            ORDER BY booking_date DESC, booking_time DESC
            """
        )

    return rows


# -------------------------
# DELETE
# -------------------------

async def delete_booking_by_id(booking_id: int):
    pool = get_pool()

    async with pool.acquire() as conn:
        await conn.execute(
            "DELETE FROM bookings WHERE id = $1",
            booking_id
        )
