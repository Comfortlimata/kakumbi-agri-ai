# backend/features/chatbot.py

import json
from groq import Groq
from backend import config

# Initialize Groq client
groq_client = Groq(api_key=config.GROQ_API_KEY)

def load_knowledge_base():
    """Loads the agricultural rules from our JSON file to give the AI context."""
    try:
        with open('backend/data/agri_knowledge.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

async def generate_chatbot_response(user_message: str, history: list = [], language: str = 'en'):
    """
    Generates a conversational response from the AI chatbot using Groq AI
    Optimized for Zambian agriculture context
    """
    knowledge = load_knowledge_base()
    
    # --- ZAMBIAN CONTEXT PROMPT ---
    system_prompt = f"""
    You are 'Kakumbi Agri AI', an expert AI agronomist for Zambian farmers. 
    Your goal is to provide specific, actionable, and scientifically-grounded advice.

    **Your Instructions:**
    1.  **Respond in the requested language:** '{language}' (e.g., 'en' for English, 'bem' for Bemba, 'ny' for Nyanja). ALL of your output MUST be in this language.
    2.  **Be an Expert:** Do not give vague advice. Provide concrete steps.
    3.  **Zambian Context:** Focus on Zambian crops, climate, and farming practices.
    4.  **Main Crops:** {', '.join(config.ZAMBIAN_CROPS[:7])}
    5.  **Seasons:** Rainy Season ({config.RAINY_SEASON}), Dry Season ({config.DRY_SEASON})
    6.  **Climate:** Tropical with distinct wet/dry seasons
    7.  **Common Challenges:** Drought, Fall Armyworm, maize diseases, soil degradation
    8.  **Currency:** Use Kwacha (K) for prices
    9.  **Local Context:** Reference Zambian agro-dealers like ZamSeed, Omnia, Yara when suggesting products
    10. **Be Practical:** Your advice must be practical for small-scale farmers in Zambia.
    11. **Keep it Simple:** Use simple language and format your response with bullet points for clarity. Use emojis where appropriate.

    **Knowledge Base for Your Reference:** {json.dumps(knowledge)}
    """

    # --- Prepare the conversation history for the AI ---
    messages = [{"role": "system", "content": system_prompt}]

    for entry in history:
        messages.append({"role": "user", "content": entry.get("user", "")})
        messages.append({"role": "assistant", "content": entry.get("assistant", "")})

    # Add the latest user message
    messages.append({"role": "user", "content": user_message})

    # --- Call the Groq AI Model ---
    try:
        response = groq_client.chat.completions.create(
            model=config.AI_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=1000,
            top_p=0.9
        )

        ai_response = response.choices[0].message.content

        return {
            "response": ai_response,
            "status": "success"
        }

    except Exception as e:
        print(f"Chatbot AI Error: {e}")
        return {
            "response": f"I apologize, I'm having technical difficulties. Please try again. Error: {str(e)}",
            "status": "error"
        }

