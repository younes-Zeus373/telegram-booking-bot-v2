# state.py

# In-memory storage (MVP)
_user_steps = {}
_user_bookings = {}
_admin_bookings = {}


# -------------------------
# USER FLOW STATE
# -------------------------

def start_booking(chat_id: int):
    _user_steps[chat_id] = "date"
    _user_bookings[chat_id] = {}


def get_step(chat_id: int):
    return _user_steps.get(chat_id)


def set_step(chat_id: int, step: str):
    _user_steps[chat_id] = step


def clear_booking(chat_id: int):
    _user_steps.pop(chat_id, None)
    _user_bookings.pop(chat_id, None)


def save_field(chat_id: int, key: str, value):
    if chat_id not in _user_bookings:
        _user_bookings[chat_id] = {}
    _user_bookings[chat_id][key] = value


def get_booking(chat_id: int):
    return _user_bookings.get(chat_id, {})


# -------------------------
# ADMIN STATE
# -------------------------

def set_admin_bookings(chat_id: int, booking_ids: list[int]):
    _admin_bookings[chat_id] = booking_ids


def get_admin_bookings(chat_id: int):
    return _admin_bookings.get(chat_id)


def clear_admin_bookings(chat_id: int):
    _admin_bookings.pop(chat_id, None)

# -------------------------
# ADMIN CLOSED DAYS (MVP)
# -------------------------

_closed_days = set()


def add_closed_day(day_str: str):
    _closed_days.add(day_str)


def remove_closed_day(day_str: str):
    _closed_days.discard(day_str)


def is_closed_day(day_str: str) -> bool:
    return day_str in _closed_days


def get_closed_days() -> list[str]:
    return sorted(_closed_days)

