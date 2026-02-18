# backend/config.py
# IMPORTANT: Never share this file or your API keys publicly.

# ==========================================
# AI CONFIGURATION - GROQ (FREE)
# ==========================================
GROQ_API_KEY = "gsk_YOUR_GROQ_API_KEY_HERE"  # ⚠️ Replace with your actual Groq API key
AI_MODEL = "llama-3.3-70b-versatile"  # Updated Groq model (llama-3.1-70b-versatile decommissioned)
AI_PROVIDER = "groq"

# ==========================================
# ZAMBIAN CONFIGURATION
# ==========================================

# Default Location
DEFAULT_CITY = "Lusaka"
DEFAULT_STATE = "Lusaka"
DEFAULT_COUNTRY = "ZM"

# Currency
CURRENCY = "K"  # Zambian Kwacha
CURRENCY_SYMBOL = "K"

# Zambian Crops
ZAMBIAN_CROPS = [
    "Maize", "Tobacco", "Cotton", "Cassava",
    "Sweet Potato", "Groundnuts", "Soybean",
    "Wheat", "Rice", "Sunflower", "Beans",
    "Cowpeas", "Sorghum", "Millet"
]

# Zambian Provinces
ZAMBIAN_PROVINCES = [
    "Central", "Copperbelt", "Eastern", "Luapula",
    "Lusaka", "Muchinga", "Northern", "North-Western",
    "Southern", "Western"
]

# Zambian Languages
ZAMBIAN_LANGUAGES = {
    "en": "English",
    "bem": "Bemba",
    "ny": "Nyanja",
    "to": "Tonga",
    "lo": "Lozi"
}

# Zambian Seasons
RAINY_SEASON = "November-April"
DRY_SEASON = "May-October"

# ==========================================
# EXISTING WEATHER API (Works globally)
# ==========================================
WEATHER_API_KEY = "YOUR_OPENWEATHERMAP_KEY_HERE"  # OpenWeatherMap - works for Zambia

# ==========================================
# LEGACY/UNUSED KEYS (Kept for compatibility)
# ==========================================
DATA_GOV_API_KEY = ""  # Not needed for Zambia
GEMINI_API_KEY = ""  # Replaced by Groq
