from db.connection import get_pool


CREATE_BOOKINGS_TABLE = """
CREATE TABLE IF NOT EXISTS bookings (
    id SERIAL PRIMARY KEY,
    chat_id BIGINT NOT NULL,
    booking_date DATE NOT NULL,
    booking_time TIME NOT NULL,
    phone VARCHAR(30) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),

    UNIQUE (booking_date, booking_time)
);
"""


async def create_tables():
    """
    Create all database tables.
    Safe to run multiple times.
    """
    pool = get_pool()

    async with pool.acquire() as conn:
        await conn.execute(CREATE_BOOKINGS_TABLE)
