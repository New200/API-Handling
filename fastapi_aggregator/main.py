import os, asyncio, random, uuid
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
import httpx

OPENWEATHER_KEY = os.getenv("OPENWEATHER_KEY", "REPLACE")
MAPBOX_KEY = os.getenv("MAPBOX_KEY", "REPLACE")

app = FastAPI(title="Aggregator API")

@app.middleware("http")
async def add_trace_id(request: Request, call_next):
    trace_id = str(uuid.uuid4())
    request.state.trace_id = trace_id
    resp = await call_next(request)
    resp.headers["X-Trace-Id"] = trace_id
    return resp

async def fetch_with_retry(client: httpx.AsyncClient, url: str, params: dict, retries: int = 3):
    for attempt in range(retries):
        try:
            r = await client.get(url, params=params, timeout=10.0)
            r.raise_for_status()
            return r.json()
        except (httpx.HTTPError, httpx.TimeoutException) as exc:
            if attempt == retries - 1:
                raise
            await asyncio.sleep((2 ** attempt) + random.random())

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/aggregate")
async def aggregate(city: str):
    async with httpx.AsyncClient() as client:
        weather_url = "https://api.openweathermap.org/data/2.5/weather"
        mapbox_url = f"https://api.mapbox.com/geocoding/v5/mapbox.places/{city}.json"

        weather_task = fetch_with_retry(client, weather_url, {"q": city, "appid": OPENWEATHER_KEY, "units": "metric"})
        geocode_task = fetch_with_retry(client, mapbox_url, {"access_token": MAPBOX_KEY})

        # call external APIs concurrently
        weather, geocode = await asyncio.gather(weather_task, geocode_task)
        return {"city": city, "weather": weather, "geocode": geocode}
