"""
Multi-Agent Travel System — 4 specialized agents:

1. Search Agent    — uses tools to find flights, hotels, attractions, weather, visa
2. Budget Agent    — analyzes cost fit, recommends best-value combinations
3. Itinerary Agent — builds detailed day-by-day plan with emojis and structure
4. Booking Agent   — generates booking confirmation, PNR, receipt

Chat Agent — used for multi-turn conversation (wraps the tool loop for ongoing chat)

Provider: Gemini primary → instant Groq fallback on rate limit.
"""
import json
from typing import Dict,List,Optional,Callable,Tuple
from .config import llm
from .tools import TOOLS,TOOL_FN

MAX=8

class PS:
    def __init__(self): self._p={"p":"gemini"}
    def call(self,msgs,tools=None): return llm(msgs,tools=tools,ps=self._p)
    @property
    def label(self): return "Gemini 2.5 Flash" if self._p["p"]=="gemini" else "Groq / Llama 3.3"

# ── helpers ───────────────────────────────────────────────────────────────────

def _tool_loop(sys,user_msg,ps,max_steps=MAX,on_step=None) -> Tuple[str,list]:
    msgs=[{"role":"system","content":sys},{"role":"user","content":user_msg}]
    trace=[]
    for step in range(max_steps):
        resp=ps.call(msgs,tools=TOOLS); msg=resp.choices[0].message
        if not msg.tool_calls:
            return msg.content,trace
        msgs.append({"role":"assistant","content":msg.content or "",
            "tool_calls":[{"id":tc.id,"type":"function",
                "function":{"name":tc.function.name,"arguments":tc.function.arguments}}
                for tc in msg.tool_calls]})
        for tc in msg.tool_calls:
            nm=tc.function.name
            try: args=json.loads(tc.function.arguments); res=TOOL_FN[nm](**args)
            except Exception as e: args={}; res=f"Error:{e}"
            e={"step":step+1,"tool":nm,"args":args,"preview":res[:300]}
            trace.append(e)
            if on_step: on_step(e)
            msgs.append({"role":"tool","tool_call_id":tc.id,"content":res})
    msgs.append({"role":"user","content":"Summarise findings now."})
    return ps.call(msgs).choices[0].message.content,trace

# ── Agent 1: Search ───────────────────────────────────────────────────────────

SEARCH_SYS="""You are a travel search specialist. Given a trip request, call ALL
relevant tools: search_flights (always first), search_hotels, search_attractions,
get_weather, check_visa (for international), budget_breakdown.
Return a comprehensive summary of all options with prices."""

def agent_search(req,ps,on_step=None):
    print("[Search Agent] starting")
    return _tool_loop(SEARCH_SYS,req,ps,on_step=on_step)

# ── Agent 2: Budget ───────────────────────────────────────────────────────────

BUDGET_SYS="""You are a travel budget analyst. Given search results and a trip
request:
1. Assess if the trip fits the stated budget.
2. Pick the single best-value flight + hotel combo.
3. If over budget: give 3 specific cheaper alternatives.
4. Call budget_breakdown to show the exact cost split.
Be direct with Rs. amounts."""

def agent_budget(search,req,ps):
    print("[Budget Agent] starting")
    text,trace=_tool_loop(BUDGET_SYS,
        f"Request: {req}\n\nSearch results:\n{search}",ps,max_steps=4)
    return text,trace

# ── Agent 3: Itinerary ────────────────────────────────────────────────────────

ITIN_SYS="""You are an expert travel itinerary builder. Create a detailed
day-by-day plan. Use this EXACT format:

## ✈️ [Origin] → [Destination] · [N] Days · [Total]

### 🛫 FLIGHT
[airline · flight no · dep time · duration · stops · price]

### 🏨 HOTEL
[name · location · nightly rate · rating]

### 📅 ITINERARY
**Day 1 — [Theme]**
🌅 Morning: [activity]
☀️ Afternoon: [activity]  
🌙 Evening: [restaurant/activity]
💰 Day spend: Rs.X,XXX

**Day 2 — [Theme]**
...repeat for each day

### 💰 COST BREAKDOWN
| Item | Cost |
|------|------|
| ✈️ Flights | Rs.XX,XXX |
| 🏨 Hotel (Xnights) | Rs.XX,XXX |
| 🎯 Activities | Rs.X,XXX |
| 🍽️ Food | Rs.X,XXX |
| **Total** | **Rs.XX,XXX** |

### 💡 TRAVEL TIPS
[4-5 practical tips with emojis]

Make it vivid, specific, and exciting."""

def agent_itinerary(search,budget,req,ps):
    print("[Itinerary Agent] starting")
    resp=ps.call([
        {"role":"system","content":ITIN_SYS},
        {"role":"user","content":f"Request: {req}\nSearch:\n{search}\nBudget:\n{budget}\nBuild itinerary."}
    ])
    print("[Itinerary Agent] done")
    return resp.choices[0].message.content

# ── Agent 4: Booking ──────────────────────────────────────────────────────────

BOOKING_SYS="""You are a travel booking agent. Generate a complete booking
confirmation using this EXACT format with the marker lines:

---BOOKING CONFIRMED---
╔══════════════════════════════════════════╗
║  🎉  BOOKING CONFIRMED — TravelAI        ║
╚══════════════════════════════════════════╝

📋 BOOKING REFERENCE: TRV-[8 alphanumeric]
📅 Booking date: [today's date]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✈️  FLIGHT DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Airline:       [name]
Flight No:     [code]
Route:         [Origin → Destination]
Date:          [date]
Departure:     [time]
Arrival:       [time]
Duration:      [duration]
Class:         Economy
PNR:           [6-char alphanumeric]
Baggage:       15kg check-in + 7kg cabin

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🏨  HOTEL DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Hotel:         [name]
Location:      [area, city]
Check-in:      [date] after 2:00 PM
Check-out:     [date] by 12:00 PM
Room:          Standard Double / Deluxe
Confirmation:  [6-char code]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💳  PAYMENT RECEIPT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✈️  Flight:           Rs.[amount]
🏨  Hotel:            Rs.[amount]
🔧  Taxes & fees:     Rs.[amount]
──────────────────────────────
💰  TOTAL PAID:       Rs.[amount]

Payment method:  [method]
Transaction ID:  TXN-[10 digits]
Payment status:  ✅ SUCCESS

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📧 Confirmation sent to registered email
📱 E-tickets sent via SMS
🔔 Check-in opens 48hrs before departure
---END BOOKING---

Generate realistic reference codes and times."""

def agent_booking(itinerary,payment,ps):
    print("[Booking Agent] starting")
    resp=ps.call([
        {"role":"system","content":BOOKING_SYS},
        {"role":"user","content":f"Payment: {payment}\nItinerary:\n{itinerary}\nGenerate confirmation."}
    ])
    print("[Booking Agent] done")
    return resp.choices[0].message.content

# ── Chat Agent (multi-turn) ───────────────────────────────────────────────────

CHAT_SYS="""You are a smart, friendly AI travel assistant on the TravelAI booking platform.

Help users plan and book trips through conversation. You have travel tools.

When given a trip request:
1. Call search_flights (round-trip by default), search_hotels, search_attractions, get_weather
2. Present options clearly with real prices from tool results
3. Always ask or confirm: number of travelers, exact dates, budget
4. Handle budget issues by suggesting alternatives
5. When user confirms booking with payment method — generate the full confirmation

ROUND-TRIP: Always search and show BOTH outbound and return flights by default.

When user says "book", "confirm", "yes", "pay by X" — generate this EXACT output:

First write a friendly confirmation message, then output the structured block:

===TICKET===
{
  "origin": "Mumbai",
  "destination": "Dubai",
  "dates": "10 Jan – 14 Jan 2026",
  "days": 4,
  "pax": 2,
  "outbound_flight": {
    "airline": "Emirates",
    "flight_no": "EK-507",
    "dep_time": "09:30",
    "arr_time": "11:45",
    "duration": "3h 15m",
    "stops": "Non-stop",
    "class": "Economy",
    "dep_date": "10 Jan 2026",
    "pnr": "EK7X2Q"
  },
  "return_flight": {
    "airline": "Emirates",
    "flight_no": "EK-508",
    "dep_time": "14:00",
    "arr_time": "19:30",
    "duration": "3h 30m",
    "stops": "Non-stop",
    "class": "Economy",
    "dep_date": "14 Jan 2026",
    "pnr": "EK9R4M"
  },
  "hotel": {
    "name": "Marriott Downtown Dubai",
    "location": "Downtown, Dubai",
    "stars": 5,
    "nights": 4,
    "room": "Deluxe King Room",
    "checkin": "10 Jan 2026",
    "checkout": "14 Jan 2026",
    "conf": "HTL-7X2QP9",
    "breakfast": true
  },
  "local_tours": [
    {"name": "Desert Safari with BBQ dinner", "date": "11 Jan 2026", "duration": "6 hours", "price_per_person": 4500, "ref": "TOUR-DS01"},
    {"name": "Dubai City Tour & Burj Khalifa", "date": "12 Jan 2026", "duration": "5 hours", "price_per_person": 3200, "ref": "TOUR-BK02"},
    {"name": "Dubai Creek & Gold Souk Tour", "date": "13 Jan 2026", "duration": "3 hours", "price_per_person": 1800, "ref": "TOUR-GS03"}
  ],
  "flight_cost": "Rs.56,000",
  "hotel_cost": "Rs.48,000",
  "tours_cost": "Rs.18,900",
  "taxes": "Rs.6,500",
  "total": "Rs.1,29,400",
  "payment": "UPI · om@oksbi",
  "itinerary": "Day 1 (10 Jan): Arrive Dubai, check-in Marriott, Dubai Mall & Fountain Show\\nDay 2 (11 Jan): Desert Safari with BBQ dinner\\nDay 3 (12 Jan): Burj Khalifa & Dubai City Tour\\nDay 4 (13 Jan): Dubai Creek, Gold Souk, shopping\\nDay 5 (14 Jan): Check-out, return flight"
}
===END TICKET===

IMPORTANT RULES FOR THE JSON:
- Fill ALL fields with REAL values from THIS specific booking (not the example above)
- Generate realistic PNR codes (6 alphanumeric), hotel conf (HTL-XXXXXX), tour refs (TOUR-XXXX)
- local_tours: list 2-4 activities specific to the destination
- prices must be consistent with what you quoted the user
- itinerary: one line per day with actual activities
- dates must match the user's request
- pax must match what the user said (default 1)"""


def chat_turn(history:List[Dict],on_step=None) -> Dict:
    import re
    ps=PS()
    msgs=[{"role":"system","content":CHAT_SYS}]+history
    trace=[]
    for step in range(MAX):
        resp=ps.call(msgs,tools=TOOLS); msg=resp.choices[0].message
        if not msg.tool_calls:
            reply=msg.content or ""
            booked="===TICKET===" in reply
            ticket=None
            if booked:
                # Extract and parse the structured JSON ticket
                m=re.search(r'===TICKET===\s*([\s\S]*?)\s*===END TICKET===',reply)
                if m:
                    raw_json=m.group(1).strip()
                    try:
                        ticket=json.loads(raw_json)
                    except Exception:
                        # Retry with strict=False to allow control chars (newlines in strings)
                        try:
                            ticket=json.loads(raw_json,strict=False)
                        except Exception as ex:
                            print(f"[Ticket parse error] {ex}")
                            ticket=None
                # Remove the raw JSON from the displayed reply
                display_reply=re.sub(r'===TICKET===[\s\S]*?===END TICKET===','',reply).strip()
            else:
                display_reply=reply
            return {
                "reply":display_reply,
                "trace":trace,
                "booked":booked,
                "ticket":ticket,
                "provider":ps.label
            }
        msgs.append({"role":"assistant","content":msg.content or "",
            "tool_calls":[{"id":tc.id,"type":"function",
                "function":{"name":tc.function.name,"arguments":tc.function.arguments}}
                for tc in msg.tool_calls]})
        for tc in msg.tool_calls:
            nm=tc.function.name
            try: args=json.loads(tc.function.arguments); res=TOOL_FN[nm](**args)
            except Exception as e: args={}; res=f"Error:{e}"
            entry={"step":step+1,"tool":nm,"args":args,"preview":res[:400]}
            trace.append(entry)
            if on_step: on_step(entry)
            msgs.append({"role":"tool","tool_call_id":tc.id,"content":res})
    msgs.append({"role":"user","content":"Respond now."})
    r=ps.call(msgs)
    return {"reply":r.choices[0].message.content,"trace":trace,"booked":False,"ticket":None,"provider":ps.label}

# ── Full pipeline ─────────────────────────────────────────────────────────────

def full_plan(req,on_step=None) -> Dict:
    """Run Search→Budget→Itinerary agents. Returns all outputs."""
    ps=PS(); all_trace=[]
    search,t1=agent_search(req,ps,on_step)
    all_trace.extend(t1)
    budget,t2=agent_budget(search,req,ps)
    all_trace.extend(t2)
    itin=agent_itinerary(search,budget,req,ps)
    return {"search":search,"budget":budget,"itinerary":itin,
            "trace":all_trace,"provider":ps.label}