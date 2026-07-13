"""In-memory DB — swap for SQLite/Postgres in production."""
import random, string
from datetime import datetime

def _id(prefix="", n=8):
    return prefix + "".join(random.choices(string.ascii_uppercase + string.digits, k=n))

USERS = {"u1": {
    "id": "u1", "name": "Om Badoni", "email": "om@example.com",
    "phone": "+91 98765 43210", "passport": "A1234567",
    "nationality": "Indian", "dob": "2002-05-15",
    "prefs": {"budget": "mid", "seat": "window", "meal": "veg"},
    "wallet": 500000,
    "cards": [{"type": "Visa", "last4": "4242", "exp": "12/26"},
              {"type": "Mastercard", "last4": "8888", "exp": "06/25"}],
    "joined": "Jan 2024"
}}

BOOKINGS = {}
SESSIONS = {}
WISHLIST = {"u1": ["Bali", "Paris", "Tokyo", "Santorini"]}


def user(): return USERS["u1"]
def save_user(d): USERS["u1"].update(d); return USERS["u1"]
def all_bookings(): return sorted(BOOKINGS.values(), key=lambda x: x["created"], reverse=True)
def get_booking(bid): return BOOKINGS.get(bid)

def create_booking(data):
    """
    data must contain structured fields:
      origin, destination, dates, days, pax,
      outbound_flight, return_flight, hotel, local_tours,
      flight_cost, hotel_cost, tours_cost, taxes, total,
      payment, outbound_pnr, return_pnr, hotel_conf
    """
    bid = _id("TRV-")
    txn = _id("TXN-", 10)
    b = {
        "id": bid, "user": "u1", "status": "Confirmed",
        "payment_status": "Paid", "txn": txn,
        "created": datetime.now().strftime("%d %b %Y, %H:%M"),
        **data
    }
    BOOKINGS[bid] = b
    return b

def cancel_booking(bid):
    b = BOOKINGS.get(bid)
    if not b: return None
    b["status"] = "Cancelled"
    b["payment_status"] = "Refund Initiated"
    return b

def get_session(sid): return SESSIONS.get(sid, [])
def put_session(sid, msgs): SESSIONS[sid] = msgs
def del_session(sid): SESSIONS.pop(sid, None)
def get_wishlist(): return WISHLIST.get("u1", [])

def toggle_wish(dest):
    wl = WISHLIST.setdefault("u1", [])
    if dest in wl: wl.remove(dest); return False
    wl.append(dest); return True