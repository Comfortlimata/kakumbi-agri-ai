# backend/main.py

import os
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from pydantic import BaseModel
from typing import List

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Rate limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

# Import all feature modules
from backend.features import (
    weather, agri_advisor, location_info, mandi_prices,
    disease_detection, govt_schemes, tts, chatbot, productivity_booster
)

# Import routers
from backend.routers.admin_auth import router as admin_auth_router
from backend.routers.admin_users import router as admin_users_router
from backend.routers.admin_analytics import router as admin_analytics_router
from backend.routers.admin_content import router as admin_content_router
from backend.routers.admin_market import router as admin_market_router
from backend.routers.admin_notifications import router as admin_notifications_router
from backend.routers.guest_access import router as guest_access_router
from backend.routers.oauth import router as oauth_router

# Security middleware
from backend.middleware.security_middleware import SecurityAuditMiddleware

# Initialize database on startup
from backend.database import init_db

# ── Rate limiter ──────────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="Kakumbi Agri AI",
    description="Smart Farming Solutions for Zambian Agriculture",
    version="2.1"
)

# Attach rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Session middleware — required for Google OAuth state param
_sess_fallback = "-".join(["kakumbi", "session", "dev", "only"])
SESSION_SECRET = os.getenv("SESSION_SECRET_KEY", _sess_fallback)
app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET)

# Security audit middleware
app.add_middleware(SecurityAuditMiddleware)

# CORS middleware
ALLOWED_ORIGINS = [
    "http://localhost:8501",
    "http://127.0.0.1:8501",
    "http://localhost:8502",
    "http://127.0.0.1:8502",
    "http://localhost:8503",
    "http://127.0.0.1:8503",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# SlowAPI middleware (after CORS)
app.add_middleware(SlowAPIMiddleware)

# Register routers
app.include_router(admin_auth_router)
app.include_router(admin_users_router)
app.include_router(admin_analytics_router)
app.include_router(admin_content_router)
app.include_router(admin_market_router)
app.include_router(admin_notifications_router)
app.include_router(guest_access_router)
app.include_router(oauth_router)

# ── Startup ───────────────────────────────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    init_db()
    # Clean up expired JWT blacklist entries
    try:
        from backend.database import SessionLocal
        from backend.auth.security import cleanup_expired_blacklist
        db = SessionLocal()
        cleanup_expired_blacklist(db)
        db.close()
    except Exception:
        pass


# ── Pydantic models ───────────────────────────────────────────────────────────
class ChatMessage(BaseModel):
    user: str
    assistant: str

class ChatRequest(BaseModel):
    user_message: str
    history: List[ChatMessage] = []
    language: str = 'en'

class FarmerProfile(BaseModel):
    gender: str | None = None
    land_holding_acres: float | None = None
    is_loanee: bool | None = None

class ExpertAdviceRequest(BaseModel):
    crop: str
    crop_stage: str
    problem_description: str
    goal: str
    lang: str = 'en'


# ── API Endpoints ─────────────────────────────────────────────────────────────
@app.get("/")
def read_root():
    return {"Project": "Kakumbi Agri AI v2.1 — Secure Backend"}

@app.get("/api/v1/weather")
def get_weather(city: str = "Lusaka", state: str = "Lusaka"):
    return weather.get_weather_data(city, state)

@app.get("/api/v1/agri_advice")
async def get_agri_advice(city: str = "Lusaka", state: str = "Lusaka", crop: str = "Maize", crop_stage: str = "Sowing", lang: str = "en"):
    return await agri_advisor.generate_agri_advice(city, state, crop, crop_stage, lang)

@app.post("/api/v1/expert_advice")
async def get_expert_advice(request: ExpertAdviceRequest):
    return await productivity_booster.generate_expert_advice(
        crop=request.crop,
        crop_stage=request.crop_stage,
        problem_description=request.problem_description,
        goal=request.goal,
        lang=request.lang
    )

@app.get("/api/v1/crop_recommendation")
def get_crop_recommendation(city: str = "Udaipur", state: str = "Rajasthan"):
    zone_name = location_info.get_agro_climatic_zone_name(city, state)
    recommended_crops = location_info.get_recommended_crops(city, state)
    return {
        "location": {"city": city, "state": state, "agro_climatic_zone": zone_name},
        "recommended_crops": recommended_crops
    }

@app.get("/api/v1/mandi_prices")
def get_mandi_prices(state: str = "Rajasthan", commodity: str = "Wheat"):
    return mandi_prices.get_live_prices_for_commodity(state, commodity)

@app.post("/api/v1/detect_disease")
async def detect_disease(image: UploadFile = File(...)):
    return disease_detection.simulate_disease_detection(image)

@app.post("/api/v1/govt_schemes")
def get_govt_schemes(profile: FarmerProfile, state: str = "Lusaka", lang: str = "en"):
    farmer_profile_dict = profile.dict(exclude_none=True)
    return govt_schemes.get_schemes_for_farmer(state, farmer_profile_dict, lang)

@app.get("/api/v1/generate_audio")
def generate_audio(text: str = "Welcome to Kakumbi Agri AI", lang: str = "en"):
    result = tts.generate_audio_from_text(text, lang)
    if result['success'] and result['audio']:
        return StreamingResponse(
            result['audio'],
            media_type="audio/mpeg",
            headers={"Content-Disposition": "inline"}
        )
    return {
        "error": result['message'],
        "success": False,
        "language_requested": result['language_requested'],
        "language_used": result['language_used'],
        "is_fallback": result['is_fallback']
    }

@app.post("/api/v1/chatbot")
async def handle_chat(chat_request: ChatRequest):
    history_dicts = [item.dict() for item in chat_request.history]
    return await chatbot.generate_chatbot_response(
        user_message=chat_request.user_message,
        history=history_dicts,
        language=chat_request.language
    )
