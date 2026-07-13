"""TravelAI — FastAPI backend."""
import pathlib
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List

from src.agents import chat_turn, full_plan, agent_booking, PS
from src.db import (user, save_user, all_bookings, get_booking, create_booking,
                    cancel_booking, get_session, put_session, del_session,
                    get_wishlist, toggle_wish)

app = FastAPI(title="TravelAI")
FE = pathlib.Path(__file__).parent / "frontend"


@app.get("/")
def index(): return FileResponse(FE / "index.html")


# ── Profile ───────────────────────────────────────────────────────────────────
class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    passport: Optional[str] = None
    nationality: Optional[str] = None
    dob: Optional[str] = None
    prefs: Optional[dict] = None


@app.get("/api/me")
def me(): return user()


@app.put("/api/me")
def update_me(d: UserUpdate):
    u = {}
    for f in ["name", "email", "phone", "passport", "nationality", "dob"]:
        v = getattr(d, f)
        if v: u[f] = v
    if d.prefs: u["prefs"] = {**user().get("prefs", {}), **d.prefs}
    return save_user(u)


# ── Bookings ──────────────────────────────────────────────────────────────────
class BookIn(BaseModel):
    origin: str = ""
    destination: str = ""
    dates: str = "Flexible"
    days: int = 1
    pax: int = 1
    outbound_flight: Optional[dict] = None
    return_flight: Optional[dict] = None
    hotel: Optional[dict] = None
    local_tours: Optional[list] = None
    flight_cost: str = ""
    hotel_cost: str = ""
    tours_cost: str = ""
    taxes: str = ""
    total: str = ""
    payment: str = "UPI"
    itinerary: str = ""
    chat_summary: str = ""


@app.get("/api/bookings")
def bookings(): return all_bookings()


@app.get("/api/bookings/{bid}")
def booking(bid: str):
    b = get_booking(bid)
    if not b: raise HTTPException(404, "Not found")
    return b


@app.post("/api/bookings")
def book(d: BookIn): return create_booking(d.dict())


@app.delete("/api/bookings/{bid}")
def cancel(bid: str):
    b = cancel_booking(bid)
    if not b: raise HTTPException(404, "Not found")
    return b


# ── Chat ──────────────────────────────────────────────────────────────────────
class ChatIn(BaseModel):
    sid: str = "default"
    msg: str


@app.post("/api/chat")
def chat(d: ChatIn):
    h = get_session(d.sid)
    h.append({"role": "user", "content": d.msg})
    try:
        result = chat_turn(h)
    except Exception as ex:
        print(f"[Chat error] {ex}")
        # Roll back the user message we just added so the session stays clean
        if h and h[-1].get("role") == "user":
            h.pop()
        put_session(d.sid, h)
        msg = str(ex)
        if any(k in msg for k in ("429", "quota", "rate", "Rate")):
            friendly = ("⚠️ Both AI providers have hit their free-tier limits for now. "
                        "Please wait a few minutes and try again, or try a shorter request.")
        else:
            friendly = ("⚠️ Something went wrong while planning. Please try rephrasing "
                        "your request, or try again in a moment.")
        return {"reply": friendly, "trace": [], "booked": False,
                "ticket": None, "provider": "—"}

    h.append({"role": "assistant", "content": result["reply"]})
    put_session(d.sid, h)

    # If booking confirmed and we got a clean ticket, save it immediately
    if result.get("booked") and result.get("ticket"):
        t = result["ticket"]
        try:
            booking_data = {
                "origin": t.get("origin", ""),
                "destination": t.get("destination", ""),
                "dates": t.get("dates", ""),
                "days": t.get("days", 1),
                "pax": t.get("pax", 1),
                "outbound_flight": t.get("outbound_flight"),
                "return_flight": t.get("return_flight"),
                "hotel": t.get("hotel"),
                "local_tours": t.get("local_tours", []),
                "flight_cost": t.get("flight_cost", ""),
                "hotel_cost": t.get("hotel_cost", ""),
                "tours_cost": t.get("tours_cost", ""),
                "taxes": t.get("taxes", ""),
                "total": t.get("total", ""),
                "payment": t.get("payment", "UPI"),
                "itinerary": t.get("itinerary", ""),
                "chat_summary": result["reply"][:500],
            }
            saved = create_booking(booking_data)
            result["booking_id"] = saved["id"]
        except Exception as ex:
            print(f"[AutoBook error] {ex}")

    return result


@app.delete("/api/chat/{sid}")
def clear_chat(sid: str):
    del_session(sid)
    return {"ok": True}


# ── Full plan ─────────────────────────────────────────────────────────────────
class PlanIn(BaseModel):
    req: str


@app.post("/api/plan")
def plan(d: PlanIn): return full_plan(d.req)


# ── Wishlist ──────────────────────────────────────────────────────────────────
@app.get("/api/wishlist")
def wishlist(): return get_wishlist()


@app.post("/api/wishlist/{dest}")
def wish(dest: str): return {"added": toggle_wish(dest), "dest": dest}