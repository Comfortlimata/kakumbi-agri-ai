# backend/features/agri_advisor.py

import json
from groq import Groq
from backend.features import weather
from backend.features import location_info
from backend.features import rule_engine
from backend import config

# Initialize Groq client
groq_client = Groq(api_key=config.GROQ_API_KEY)

async def generate_agri_advice(city: str, state: str, crop: str, crop_stage: str, lang: str = 'en'):
    """
    Generates farming advice based on weather and crop stage
    Customized for Zambian conditions
    """

    # Get agro-climatic zone (will work globally)
    agro_climatic_zone = location_info.get_agro_climatic_zone_name(city, state)

    # Get weather data for the city
    weather_data = weather.get_weather_data(city, state)
    if "error" in weather_data:
        return {"error": "Could not fetch weather data to generate advice."}

    # Get rule-based advice
    rule_based_advice = rule_engine.generate_rule_based_advice(weather_data, crop, crop_stage)

    # Extract weather info
    temp = weather_data.get("temperature", "N/A")
    conditions = weather_data.get("description", "N/A")
    humidity = weather_data.get("humidity", "N/A")

    # --- ZAMBIAN AGRICULTURE PROMPT ---
    prompt = f"""
    You are a Zambian agriculture expert. Provide farming advice for:
    
    **Location:** {city}, Zambia
    **Agro-Climatic Zone:** {agro_climatic_zone}
    **Current Weather:**
    - Temperature: {temp}°C
    - Conditions: {conditions}
    - Humidity: {humidity}%
    
    **Crop Information:**
    - Crop: {crop}
    - Growth Stage: {crop_stage}
    
    **Structured Advice from Rules:** {json.dumps(rule_based_advice)}
    
    **Language:** Respond entirely in '{lang}'
    
    **Provide:**
    1. **Weather Impact:** How does current weather affect this crop at this stage?
    2. **Immediate Actions:** What should the farmer do in next 3-7 days?
    3. **Irrigation Advice:** Water needs based on current weather
    4. **Risk Alert:** Any weather-related risks (frost, heat stress, heavy rain, drought)?
    5. **Fertilizer Timing:** Should they apply nutrients now?
    6. **Productivity Tips:** One specific tip for '{crop}' at '{crop_stage}' to achieve better yields
    
    **Zambian Context:**
    - Main crops: {', '.join(config.ZAMBIAN_CROPS[:7])}
    - Rainy Season: {config.RAINY_SEASON}
    - Dry Season: {config.DRY_SEASON}
    - Use Kwacha (K) for prices
    - Use hectares for area, kg for weight, liters for volume
    - Reference local suppliers: ZamSeed, Omnia, Yara
    
    Keep advice practical for Zambian small-scale farmers. Use emojis and bullet points.
    """

    try:
        response = groq_client.chat.completions.create(
            model=config.AI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=800
        )

        ai_summary = response.choices[0].message.content

        return {
            "agro_climatic_zone": agro_climatic_zone,
            "live_weather": weather_data,
            "ai_summary": ai_summary.strip(),
            "status": "success"
        }

    except Exception as e:
        print(f"AI API Error: {e}")
        return {
            "agro_climatic_zone": agro_climatic_zone,
            "live_weather": weather_data,
            "ai_summary": f"Unable to generate AI advice. Error: {str(e)}",
            "status": "error"
        }


