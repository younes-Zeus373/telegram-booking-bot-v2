from datetime import time,timedelta

BOT_TOKEN = "REPLACE_ME"
ADMIN_CHAT_ID = 0

OPENING_TIME = time(9, 0)     # 09:00
CLOSING_TIME = time(18, 0)    # 18:00

LUNCH_BREAK_START = time(12, 30)
LUNCH_BREAK_END = time(13, 30)

APPOINTMENT_DURATION_MINUTES = timedelta(minutes=30)   #30min

# Days when the clinic is closed (YYYY-MM-DD)
CLOSED_DATES = {
    "2026-02-01",
    "2026-02-10",
}



