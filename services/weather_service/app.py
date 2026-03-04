#!/usr/bin/env python3
"""
Advanced async FastAPI Weather Microservice (Open-Meteo provider).
Features:
- Async HTTPX requests with retries
- Provider abstraction (OpenMeteoProvider)
- Optional Redis caching (via REDIS_URL)
- Simple in-memory user store and fallback cache
- Health, weather, user-weather, and alerts/test endpoints
- Env-configurable TTL and retries
"""
from __future__ import annotations

import asyncio
import os
import logging
import json
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

import httpx
from fastapi import FastAPI, HTTPException, Query, Path
from pydantic import BaseModel
from dotenv import load_dotenv

# Optional redis (only import if configured at runtime)
try:
    import redis.asyncio as aioredis  # type: ignore
except Exception:  # pragma: no cover - optional
    aioredis = None

load_dotenv()

# Config
WEATHER_CACHE_TTL = int(os.getenv("WEATHER_CACHE_TTL", "600"))
REDIS_URL = os.getenv("REDIS_URL")
HTTPX_RETRIES = int(os.getenv("HTTPX_RETRIES", "3"))
HTTPX_BACKOFF = float(os.getenv("HTTPX_BACKOFF", "0.5"))
PROVIDER = os.getenv("WEATHER_PROVIDER", "open-meteo")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

logging.basicConfig(level=LOG_LEVEL)
logger = logging.getLogger("weather_service")

app = FastAPI(title="Kakumbi Weather Service", version="0.1.0")

# Minimal user store
USER_STORE: Dict[str, Dict[str, float]] = {
    "demo_user": {"lat": -13.5306, "lon": 27.8493},
}

# In-memory fallback cache when Redis is not available
_in_memory_cache: Dict[str, Dict[str, Any]] = {"_meta": {}}

# Models
class WeatherResponse(BaseModel):
    provider: str
    latitude: float
    longitude: float
    temperature_c: Optional[float] = None
    windspeed: Optional[float] = None
    time: Optional[str] = None
    raw: Optional[Dict[str, Any]] = None


class AlertRequest(BaseModel):
    user_id: str


# Provider abstraction
class BaseProvider:
    name = "base"

    async def get_weather(self, lat: float, lon: float) -> WeatherResponse:
        raise NotImplementedError


class OpenMeteoProvider(BaseProvider):
    name = "open-meteo"

    BASE_URL = "https://api.open-meteo.com/v1/forecast"

    async def get_weather(self, lat: float, lon: float) -> WeatherResponse:
        params = {
            "latitude": lat,
            "longitude": lon,
            "current_weather": "true",
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            for attempt in range(HTTPX_RETRIES):
                try:
                    resp = await client.get(self.BASE_URL, params=params)
                    resp.raise_for_status()
                    payload = resp.json()
                    current = payload.get("current_weather") or {}
                    return WeatherResponse(
                        provider=self.name,
                        latitude=float(payload.get("latitude", lat)),
                        longitude=float(payload.get("longitude", lon)),
                        temperature_c=current.get("temperature"),
                        windspeed=current.get("windspeed"),
                        time=current.get("time"),
                        raw=payload,
                    )
                except (httpx.RequestError, httpx.HTTPStatusError) as exc:
                    logger.warning("OpenMeteo request failed (attempt %s/%s): %s", attempt + 1, HTTPX_RETRIES, exc)
                    if attempt + 1 >= HTTPX_RETRIES:
                        raise
                    await asyncio.sleep(HTTPX_BACKOFF * (2 ** attempt))


# Provider factory
def get_provider(name: str) -> BaseProvider:
    if name == "open-meteo":
        return OpenMeteoProvider()
    raise ValueError(f"Unknown provider: {name}")


# Redis client helper
_redis_client: Optional[Any] = None

async def get_redis():
    global _redis_client
    if REDIS_URL is None or aioredis is None:
        return None
    if _redis_client is None:
        _redis_client = aioredis.from_url(REDIS_URL)
    return _redis_client


# Simple cache helpers (tries Redis first, then in-memory)
async def cache_get(key: str) -> Optional[str]:
    r = await get_redis()
    if r:
        try:
            val = await r.get(key)
            if val is None:
                return None
            if isinstance(val, bytes):
                return val.decode()
            return val
        except Exception as exc:  # pragma: no cover - environment dependent
            logger.exception("Redis get failed: %s", exc)
    # Fallback in-memory
    item = _in_memory_cache.get(key)
    if not item:
        return None
    if item["expires_at"] < datetime.utcnow():
        del _in_memory_cache[key]
        return None
    return json.dumps(item["value"]) if not isinstance(item["value"], str) else item["value"]


async def cache_set(key: str, value: Any, ttl: int = WEATHER_CACHE_TTL) -> None:
    r = await get_redis()
    if r:
        try:
            payload = json.dumps(value)
            await r.set(key, payload, ex=ttl)
            return
        except Exception as exc:  # pragma: no cover - environment dependent
            logger.exception("Redis set failed: %s", exc)
    # Fallback in-memory
    _in_memory_cache[key] = {"value": value, "expires_at": datetime.utcnow() + timedelta(seconds=ttl)}


def make_cache_key(lat: float, lon: float) -> str:
    return f"weather:{lat:.6f}:{lon:.6f}"


# Routes
@app.get("/health")
async def health():
    """Health check"""
    return {"status": "ok", "time": datetime.utcnow().isoformat()}


@app.get("/weather/location", response_model=WeatherResponse)
async def weather_by_location(lat: float = Query(..., description="Latitude"), lon: float = Query(..., description="Longitude")):
    provider = get_provider(PROVIDER)
    key = make_cache_key(lat, lon)
    cached = await cache_get(key)
    if cached:
        try:
            data = json.loads(cached)
            # If cached is raw WeatherResponse-like, return it
            return WeatherResponse(**data)
        except Exception:
            logger.debug("Failed to decode cache payload, ignoring")
    try:
        weather = await provider.get_weather(lat, lon)
    except Exception as exc:
        logger.exception("Provider failed: %s", exc)
        raise HTTPException(status_code=502, detail="Weather provider error")
    # store cache
    try:
        await cache_set(key, weather.dict())
    except Exception:
        logger.debug("Cache set failed, continuing")
    return weather


@app.get("/weather/user/{user_id}", response_model=WeatherResponse)
async def weather_for_user(user_id: str = Path(..., description="User ID")):
    user = USER_STORE.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return await weather_by_location(lat=user["lat"], lon=user["lon"])


@app.post("/alerts/test")
async def alerts_test(req: AlertRequest):
    """Trigger a simple alert evaluation for a user and return a sample alert payload."""
    user = USER_STORE.get(req.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    # Fetch latest weather
    weather = await get_provider(PROVIDER).get_weather(user["lat"], user["lon"])
    # Simple rule: temperature < 5C => frost alert
    alerts = []
    if weather.temperature_c is not None and weather.temperature_c < 5:
        alerts.append({"type": "frost", "message": "Temperature below 5°C"})
    return {"user_id": req.user_id, "alerts": alerts, "weather": weather.dict()}


# Simple startup/shutdown for redis
@app.on_event("startup")
async def startup_event():
    if REDIS_URL and aioredis:
        try:
            await get_redis()
            logger.info("Redis configured: %s", REDIS_URL)
        except Exception:
            logger.exception("Failed to initialize Redis client")


@app.on_event("shutdown")
async def shutdown_event():
    global _redis_client
    if _redis_client is not None:
        try:
            await _redis_client.close()
        except Exception:
            logger.exception("Failed to close Redis client")


# Run with: uvicorn services.weather_service.app:app --host 0.0.0.0 --port 8080

