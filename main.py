import asyncio
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fetcher import get_prices

app = FastAPI(title="Crypto Arbitrage Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cache to avoid hammering APIs
_cache = {"data": None, "ts": 0}
CACHE_TTL = 3  # seconds

@app.get("/api/prices")
async def prices():
    now = asyncio.get_event_loop().time()
    if _cache["data"] is None or (now - _cache["ts"]) > CACHE_TTL:
        _cache["data"] = await get_prices()
        _cache["ts"] = now
    return _cache["data"]

@app.get("/", response_class=HTMLResponse)
async def root():
    with open("index.html", "r") as f:
        return f.read()