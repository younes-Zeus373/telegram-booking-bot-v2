import asyncio
from datetime import date, time

from db.connection import connect, disconnect
from db.repo import create_booking, get_bookings_by_date


async def test():
    # 1. init DB connection
    await connect()

    # 2. test insert
    result = await create_booking(
        chat_id=123,
        booking_date=date.today(),
        booking_time=time(10, 0),
        phone="0600000000"
    )

    print("Inserted:", result)
    print(await get_bookings_by_date(date.today()))

    # 3. close DB connection
    await disconnect()


if __name__ == "__main__":
    asyncio.run(test())
