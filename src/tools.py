"""Mock travel tools. Swap implementations for real APIs in production."""
import random
from typing import Dict,Callable

INTL={"paris","dubai","bangkok","singapore","london","bali","tokyo","new york",
      "sydney","rome","amsterdam","hong kong","seoul","istanbul","zurich",
      "toronto","barcelona","berlin","kuala lumpur","maldives","santorini","hawaii"}

def _intl(city): return any(k in city.lower() for k in INTL)

def search_flights(origin,destination,date="",pax=1,cabin="Economy"):
    intl=_intl(destination)
    if intl:
        airlines=["Air India","Emirates","Qatar Airways","Singapore Airlines",
                  "Lufthansa","British Airways","Vistara","IndiGo"]
        lo,hi=22000,110000; dur=f"{random.randint(6,16)}h {random.choice([0,15,30,45])}m"
    else:
        airlines=["IndiGo","Air India","Vistara","SpiceJet","GoFirst","AirAsia India"]
        lo,hi=2800,15000; dur=f"{random.randint(1,3)}h {random.choice([0,15,30,45])}m"
    options=[]
    for _ in range(4):
        price=random.randint(lo,hi)*pax
        dep=f"{random.randint(5,22):02d}:{random.choice([0,15,30,45]):02d}"
        stops=random.choice(["Non-stop","Non-stop","1 stop"])
        al=random.choice(airlines)
        fn=f"{al[:2].upper()}{random.randint(100,999)}"
        options.append(f"• {al} {fn} | Dep {dep} | {dur} | {stops} | {cabin} | Rs.{price:,}/total")
    return f"Flights {origin}→{destination} ({date or 'flexible'},{pax} pax):\n"+"\n".join(options)

def search_hotels(city,budget="mid",nights=1):
    intl=_intl(city); m=4 if intl else 1
    tiers={
        "budget":(600*m,2200*m,["Zostel","OYO Rooms","FabHotel","Treebo Trend"],"⭐⭐"),
        "mid":(3000*m,9000*m,["Ibis","Lemon Tree","Holiday Inn","Novotel","Radisson Blu"],"⭐⭐⭐"),
        "luxury":(14000*m,60000*m,["Taj","Marriott","Four Seasons","The Oberoi","ITC Grand"],"⭐⭐⭐⭐⭐"),
    }
    lo,hi,names,stars=tiers.get(budget,tiers["mid"])
    res=[]
    for n in names:
        nightly=random.randint(lo,hi)
        total=nightly*nights
        rating=round(random.uniform(3.8,4.9),1)
        bf="✓ Free breakfast" if random.random()>.4 else "✗ No breakfast"
        res.append(f"• {n} {stars} | Rs.{nightly:,}/night × {nights} = Rs.{total:,} | {rating}/5 | {bf}")
    return f"Hotels in {city} ({budget},{nights} nights):\n"+"\n".join(res)

def search_attractions(city,interests=""):
    pool=["Historic old town walking tour","Local street food & market tour",
          "City museum & art gallery","Iconic landmark visit",
          "River/harbour cruise","Cooking class","Cycling city tour",
          "Day trip to nearby village","Sunset viewpoint","Shopping district"]
    if "beach" in interests.lower():
        pool=["Beach day & water sports","Snorkelling/scuba","Sunset beach walk",
              "Beach shack dinner"]+pool
    if "mountain" in interests.lower() or "trek" in interests.lower():
        pool=["Guided mountain trek","Overnight camping","Cable car ride",
              "Valley viewpoint"]+pool
    if "history" in interests.lower() or "culture" in interests.lower():
        pool=["Heritage fort tour","Archaeological museum","Craft workshop",
              "Traditional dance show"]+pool
    picks=random.sample(pool,min(6,len(pool)))
    lines=[f"• {p} — Rs.{random.randint(300,3500):,}/person" for p in picks]
    return f"Attractions in {city}:\n"+"\n".join(lines)

def get_weather(city,month=""):
    opts=[("Sunny & warm","28–34°C","Perfect for beaches & outdoor"),
          ("Clear skies","22–28°C","Ideal for sightseeing"),
          ("Mild & pleasant","20–26°C","Comfortable all day"),
          ("Partly cloudy","24–30°C","Occasional showers, carry a jacket"),
          ("Cool & crisp","15–22°C","Great for walking, layer up")]
    cond,temp,note=random.choice(opts)
    return f"Weather in {city} ({month or 'forecast'}):\n• {cond} | {temp}\n• {note}"

def check_visa(nationality,destination):
    if not _intl(destination):
        return f"No visa needed for domestic travel to {destination}."
    opts=["Visa on Arrival — Rs.2,500 approx. Valid 30 days.",
          "e-Visa required. Apply online 72hrs ahead. ~Rs.3,800. 2–3 day processing.",
          "Visa-free for Indian passport holders. Stay up to 30 days.",
          "Embassy visa required. Apply 2 weeks ahead. ~Rs.6,500."]
    return f"Visa for {nationality}→{destination}:\n• {random.choice(opts)}"

def budget_breakdown(flight_cost,hotel_cost,days,daily=3000):
    def parse(s):
        import re
        m=re.search(r"[\d,]+",s.replace(",",""))
        return int(m.group().replace(",","")) if m else 0
    fc=parse(flight_cost); hc=parse(hotel_cost)
    act=days*daily; total=fc+hc+act
    return (f"Budget breakdown:\n• Flights: Rs.{fc:,}\n• Hotel: Rs.{hc:,}\n"
            f"• Activities & food ({days}d × Rs.{daily:,}): Rs.{act:,}\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n• TOTAL: Rs.{total:,}")

TOOLS=[
    {"type":"function","function":{"name":"search_flights","description":"Search flights between cities. Always call this first.",
     "parameters":{"type":"object","properties":{"origin":{"type":"string"},"destination":{"type":"string"},"date":{"type":"string","default":""},"pax":{"type":"integer","default":1},"cabin":{"type":"string","default":"Economy"}},"required":["origin","destination"]}}},
    {"type":"function","function":{"name":"search_hotels","description":"Search hotels in a city.",
     "parameters":{"type":"object","properties":{"city":{"type":"string"},"budget":{"type":"string","description":"budget/mid/luxury","default":"mid"},"nights":{"type":"integer","default":1}},"required":["city"]}}},
    {"type":"function","function":{"name":"search_attractions","description":"Find things to do in a city.",
     "parameters":{"type":"object","properties":{"city":{"type":"string"},"interests":{"type":"string","default":""}},"required":["city"]}}},
    {"type":"function","function":{"name":"get_weather","description":"Get weather forecast.",
     "parameters":{"type":"object","properties":{"city":{"type":"string"},"month":{"type":"string","default":""}},"required":["city"]}}},
    {"type":"function","function":{"name":"check_visa","description":"Check visa requirements.",
     "parameters":{"type":"object","properties":{"nationality":{"type":"string"},"destination":{"type":"string"}},"required":["nationality","destination"]}}},
    {"type":"function","function":{"name":"budget_breakdown","description":"Calculate total trip budget.",
     "parameters":{"type":"object","properties":{"flight_cost":{"type":"string"},"hotel_cost":{"type":"string"},"days":{"type":"integer"},"daily":{"type":"integer","default":3000}},"required":["flight_cost","hotel_cost","days"]}}},
]

TOOL_FN: Dict[str,Callable]={
    "search_flights":search_flights,"search_hotels":search_hotels,
    "search_attractions":search_attractions,"get_weather":get_weather,
    "check_visa":check_visa,"budget_breakdown":budget_breakdown,
}
