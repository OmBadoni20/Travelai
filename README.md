# TravelAI — Multi-Agent Travel Booking Platform

A full-stack travel booking web app powered by a multi-agent AI system. It looks
and works like a real travel website (MakeMyTrip / Booking.com style) — flights,
hotels, packages, bookings, offers, profile — with an AI planner that plans and
books complete trips through conversation.

## Demo

<!-- Add a screenshot here -->
![App screenshot](screenshot.png)

## Features

- **AI trip planner** — conversational agent that searches flights, hotels,
  attractions, weather, and visa info, then plans and books the whole trip
- **Real ticket generation** — structured tickets for outbound & return flights,
  hotel voucher, and individual local-tour tickets, each with PNR/reference codes
- **My Trips** — booking history with boarding-pass style ticket views and cancel
- **Full travel-site UI** — multi-tab search, destination cards, offers, profile,
  wallet, wishlist
- **Login / logout** — demo authentication gate

## Tech stack

- **Backend:** FastAPI (Python)
- **AI:** Gemini 2.5 Flash (primary) with Groq / Llama 3.3 fallback; function
  calling for travel tools; structured JSON output for reliable booking data
- **Frontend:** vanilla JavaScript single-page app, custom CSS design system

## Multi-agent design

The AI uses function-calling tools (flight search, hotel search, attractions,
weather, visa, budget) and outputs a strict structured JSON ticket that the
backend parses to create real bookings — no fragile text scraping. The provider
layer falls back from Gemini to Groq on rate limits and recovers gracefully from
malformed tool calls.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env        # add your Gemini + Groq keys
uvicorn app:app --reload    # open http://localhost:8000
```

Get free API keys: [Gemini](https://aistudio.google.com/apikey) · [Groq](https://console.groq.com)

Demo login: `om@example.com` / `demo1234` (or continue as guest)

## Project structure

```
├── app.py                 # FastAPI backend + endpoints
├── src/
│   ├── config.py          # LLM config + provider fallback
│   ├── db.py              # in-memory data store
│   ├── tools.py           # travel search tools
│   └── agents.py          # AI agents + chat + booking logic
├── frontend/index.html    # full SPA
└── requirements.txt
```

## Note

Bookings and payments are simulated (realistic mock data, generated PNRs and
transaction IDs). Real booking/payment integration requires partner APIs and a
payment gateway with KYC, which is out of scope for a portfolio project.