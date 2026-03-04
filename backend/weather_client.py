import os
import time
import requests
from typing import Optional, Dict, Any, List
from .locations import get_coords

OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY") or ""  # recommend setting env or streamlit secrets
BASE_URL = "https://api.openweathermap.org/data/2.5"
CACHE_TTL = 60 * 15  # 15 minutes


def _kelvin_to_c(k: float) -> float:
    return round(k - 273.15, 1)


def _ms_to_kmh(ms: float) -> float:
    return round(ms * 3.6, 1)


def _call_openweather(endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
    if not OPENWEATHER_API_KEY:
        raise RuntimeError("OPENWEATHER_API_KEY not configured")
    params = {**params, "appid": OPENWEATHER_API_KEY}
    url = f"{BASE_URL}/{endpoint}"
    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    return r.json()


def _normalize_current(data: Dict[str, Any]) -> Dict[str, Any]:
    main = data.get("main", {})
    wind = data.get("wind", {})
    rain = 0.0
    if "rain" in data:
        # OpenWeather sometimes gives rain: {"1h": value}
        rain = data["rain"].get("1h") or data["rain"].get("3h") or 0.0
    return {
        "temperature_c": _kelvin_to_c(main.get("temp", 0)),
        "humidity_pct": main.get("humidity"),
        "wind_kmh": _ms_to_kmh(wind.get("speed", 0.0)),
        "rain_mm": round(rain, 2),
    }


def _normalize_forecast(forecast_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out = []
    for item in forecast_list[:3]:
        temp_k = item.get("temp") if isinstance(item.get("temp"), (int, float)) else (item.get("temp", {}).get("day") if item.get("temp") else None)
        temp_c = _kelvin_to_c(temp_k) if temp_k is not None else None
        rain = 0.0
        if "rain" in item:
            rain = item.get("rain") or 0.0
        out.append({
            "date": item.get("dt_txt") or time.strftime('%Y-%m-%d', time.gmtime(item.get("dt"))) if item.get("dt") else None,
            "temperature_c": temp_c,
            "rain_mm": round(rain, 2),
            "humidity_pct": item.get("humidity") or (item.get("temp", {}).get("humidity") if item.get("temp") else None),
        })
    return out


def get_current_and_forecast_by_coords(lat: float, lon: float) -> Dict[str, Any]:
    # Use current weather + 3-day daily forecast (One Call API requires paid tiers in v3 for some features)
    # We fallback to current + 5 day / 3 hour forecast and aggregate daily values simply.
    current = _call_openweather("weather", {"lat": lat, "lon": lon, "units": "metric"})
    forecast_raw = _call_openweather("forecast", {"lat": lat, "lon": lon, "units": "metric"})

    # Normalize current: note OpenWeather returns temps in Celsius if units=metric
    norm_current = {
        "temperature_c": current.get("main", {}).get("temp"),
        "humidity_pct": current.get("main", {}).get("humidity"),
        "wind_kmh": _ms_to_kmh(current.get("wind", {}).get("speed", 0.0)),
        "rain_mm": 0.0,
    }
    if "rain" in current:
        norm_current["rain_mm"] = round(current["rain"].get("1h") or current["rain"].get("3h") or 0.0, 2)

    # Forecast: aggregate daily by taking one entry per day from forecast list (every 3h)
    items = forecast_raw.get("list", [])
    daily = []
    seen_dates = set()
    for it in items:
        dt_txt = it.get("dt_txt")
        if not dt_txt:
            continue
        day = dt_txt.split(" ")[0]
        if day in seen_dates:
            continue
        seen_dates.add(day)
        daily.append({
            "dt": it.get("dt"),
            "dt_txt": dt_txt,
            "temp": it.get("main", {}).get("temp"),
            "humidity": it.get("main", {}).get("humidity"),
            "rain": it.get("rain", {}).get("3h") if it.get("rain") else 0.0,
        })
        if len(daily) >= 3:
            break

    norm_forecast = []
    for d in daily:
        norm_forecast.append({
            "date": d.get("dt_txt", "")[:10],
            "temperature_c": d.get("temp"),
            "rain_mm": round(d.get("rain", 0.0), 2),
            "humidity_pct": d.get("humidity"),
        })

    return {"current": norm_current, "forecast": norm_forecast}


def get_current_and_forecast_by_district(province: str, district: str) -> Optional[Dict[str, Any]]:
    coords = get_coords(province, district)
    if not coords:
        return None
    return get_current_and_forecast_by_coords(coords["lat"], coords["lon"])
