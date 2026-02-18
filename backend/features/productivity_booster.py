# backend/features/productivity_booster.py

import json
from groq import Groq
from backend import config

# Initialize Groq client
groq_client = Groq(api_key=config.GROQ_API_KEY)

async def generate_expert_advice(crop: str, crop_stage: str, problem_description: str, goal: str, lang: str = 'en'):
    """
    Generates expert agricultural advice using Groq AI
    Customized for Zambian farming conditions
    """

    # --- ZAMBIAN AGRICULTURE PROMPT ---
    prompt = f"""
    You are 'Kakumbi Agri AI Expert', a world-class agronomist specializing in Zambian agriculture.
    
    **CRITICAL: Respond entirely in language code '{lang}'**
    
    **Farmer's Situation:**
    - Crop: {crop}
    - Current Growth Stage: {crop_stage}
    - Observed Problem: "{problem_description}"
    - Farmer's Goal: {goal}
    - Location: Zambia
    
    **Your Task:**
    Provide a comprehensive 4-part response:
    
    1️⃣ **DIAGNOSIS:**
       - Identify the most likely disease, pest, or deficiency
       - State confidence level (e.g., "Highly Likely", "Possible", "Needs Lab Test")
       - Explain visible symptoms and what they indicate
    
    2️⃣ **ORGANIC SOLUTIONS:**
       - Provide 2-3 specific organic/natural remedies available in Zambia
       - Include exact measurements and application methods
       - Example: "Mix 50ml neem oil with 10L water, spray at dawn, repeat weekly"
       - Mention local alternatives (e.g., ash, chili spray, intercropping)
    
    3️⃣ **CHEMICAL SOLUTIONS:**
       - Recommend 1-2 specific products available in Zambian agro-dealers
       - Include active ingredients (e.g., "Lambda-cyhalothrin 5% EC")
       - Provide dosage: "20ml per 20L water"
       - ⚠️ WARNING: "Always read product label, use protective gear, observe PHI (Pre-Harvest Interval)"
       - Mention approximate cost in Kwacha (K) if known
       - Reference local suppliers: ZamSeed, Omnia, Yara stores
    
    4️⃣ **PRODUCTIVITY TIPS (Goal: {goal}):**
       - Provide 2-3 actionable tips for '{crop}' at '{crop_stage}'
       - Focus on achieving: {goal}
       - Consider Zambian climate (Rainy: {config.RAINY_SEASON}, Dry: {config.DRY_SEASON})
       - Include timing and specific actions
       - Example: "During flowering, apply foliar feed (NPK 20:20:20) at approximately K85/kg"
    
    **Zambian Context:**
    - Main crops: {', '.join(config.ZAMBIAN_CROPS[:7])}
    - Use local measurements (hectares, kilograms, liters)
    - Reference Zambian seasons and weather patterns
    - Price estimates in Zambian Kwacha (K)
    - Common pests: Fall Armyworm, aphids, cutworms
    - Common diseases: Maize streak virus, leaf blight, rust
    
    Format clearly with emojis. Be specific and practical.
    """

    try:
        response = groq_client.chat.completions.create(
            model=config.AI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.6,  # Lower for more consistent advice
            max_tokens=2000,
            top_p=0.85
        )

        expert_plan = response.choices[0].message.content

        return {
            "expert_plan": expert_plan,
            "status": "success",
            "model_used": config.AI_MODEL
        }

    except Exception as e:
        print(f"Expert AI Error: {e}")
        return {
            "expert_plan": f"⚠️ Unable to generate advice at this time.\n\nError: {str(e)}\n\nPlease check your internet connection and Groq API key configuration.",
            "status": "error",
            "error": str(e)
        }

