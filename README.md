# TravelAI — Multi-Agent Travel Booking Platform

A full-stack travel booking web app powered by a **multi-agent AI system**. Looks
and works like a real travel website (MakeMyTrip / Booking.com style) with flights,
hotels, packages, bookings, offers, and a profile — but the planning engine is 4
collaborating AI agents.

## The multi-agent system

Four specialized agents collaborate to plan and book a trip:

1. **🔍 Search Agent** — uses tools to find flights, hotels, attractions, weather, visa
2. **💰 Budget Agent** — analyzes cost fit, recommends best-value combinations
3. **📅 Itinerary Agent** — builds a detailed day-by-day plan
4. **🎫 Booking Agent** — generates the booking confirmation, PNR, and receipt

In the AI Planner, a live pipeline panel lights up each agent as it works.

## Why multi-agent (and where it's justified)

Each agent does genuinely different reasoning — searching ≠ budgeting ≠ itinerary
building ≠ booking. That's real separation of concerns. The chat interface uses a
single tool-loop agent for fast conversation; the full pipeline uses all four.

## Features (real travel-site UX)

- **Home** — hero, multi-tab search widget (Flights / Hotels / Packages / Visa),
  popular destinations, deal banner, trust bar, stats, recent trips
- **AI Planner** — chat with the agents, live agent pipeline tracker, tool-call
  pills, smart quick replies, payment modal, booking confirmation
- **My Trips** — booking history with filters, status badges, detail modal with
  full itinerary + e-ticket
- **Offers** — promo codes and deals
- **Profile** — editable personal info, travel preferences, wallet + saved cards,
  wishlist, trip stats

## Tech stack

- **Backend**: FastAPI, Python
- **AI**: Gemini 2.5 Flash (primary) + Groq/Llama 3.3 (instant fallback), function calling
- **Frontend**: vanilla JS SPA, no framework, custom CSS design system
- **Data**: in-memory store (swap for SQLite/Postgres in production)

## Structure

```
travelai-full/
├── src/
│   ├── config.py    # LLM config + Gemini→Groq fallback
│   ├── db.py        # in-memory users, bookings, sessions, wishlist
│   ├── tools.py     # flights, hotels, attractions, weather, visa, budget
│   └── agents.py    # 4 agents + chat agent + full pipeline
├── frontend/
│   └── index.html   # complete SPA (home, planner, trips, offers, profile)
├── app.py           # FastAPI backend
├── requirements.txt
└── .env.example
```

## Setup & run

```bash
pip install -r requirements.txt
cp .env.example .env      # add your Gemini + Groq keys
uvicorn app:app --reload  # open http://localhost:8000
```

Get free keys: Gemini at aistudio.google.com/apikey, Groq at console.groq.com

## Try it

1. Home → pick a destination or use the search widget
2. AI Planner → "Plan a trip from Mumbai to Bali, 7 days, Rs.80,000, beaches"
3. Watch the 4 agents work in the sidebar
4. Say "book it" → pick payment → get a confirmation
5. My Trips → see your booking with PNR and e-ticket

## Note on free-tier limits

Each planning turn makes several LLM calls (multi-agent). On free tiers you may hit
rate limits — the app auto-switches Gemini→Groq. For heavy demos, space out requests.

## Interview talking points

- "Multi-agent where roles genuinely differ (search/budget/itinerary/booking),
  single tool-loop agent for fast chat — I matched architecture to the task."
- "Function-calling tools with a provider-fallback layer for reliability."
- "Full-stack: agent backend + a real booking-site frontend, not just a chatbot."
