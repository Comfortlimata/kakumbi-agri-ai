# backend/features/govt_schemes.py

import json
from typing import Optional

def load_schemes_data(language: str = 'en'):
    """
    Loads the government schemes data from Zambian programs.
    """
    # Try to load Zambian programs first
    try:
        with open('backend/data/zambian_programs.json', 'r', encoding='utf-8') as f:
            zambian_data = json.load(f)
            # Convert the programs dict format to schemes list format
            schemes_list = []
            for key, program in zambian_data.items():
                scheme = {
                    "id": key,
                    "name": program.get("name", key),
                    "description": program.get("description", ""),
                    "eligibility_criteria": {
                        "description": program.get("eligibility", ""),
                        "min_land_holding_acres": 0.5  # Default for most Zambian programs
                    },
                    "benefits": program.get("benefit", ""),
                    "contact": program.get("contact", ""),
                    "phone": program.get("phone", ""),
                    "category": program.get("category", "general")
                }
                schemes_list.append(scheme)
            return {"schemes": schemes_list}
    except (FileNotFoundError, json.JSONDecodeError):
        print(f"Warning: zambian_programs.json not found. Returning empty list.")
        return {"schemes": []}

def check_eligibility(scheme: dict, farmer_profile: dict) -> bool:
    """
    Checks if a farmer is eligible for a given scheme based on their profile.
    """
    criteria = scheme.get("eligibility_criteria", {})
    
    # Check gender criteria
    if "gender" in criteria and farmer_profile.get("gender"):
        if criteria["gender"].lower() != farmer_profile["gender"].lower():
            return False
            
    # Check land holding criteria
    if "min_land_holding_acres" in criteria and farmer_profile.get("land_holding_acres"):
        if farmer_profile["land_holding_acres"] < criteria["min_land_holding_acres"]:
            return False
            
    # Check if the farmer is a loanee
    if "is_loanee" in criteria and farmer_profile.get("is_loanee") is not None:
        if criteria["is_loanee"] != farmer_profile["is_loanee"]:
            return False
            
    # If all checks pass, the farmer is eligible
    return True

def get_schemes_for_farmer(state: str, farmer_profile: dict, language: str = 'en'):
    """
    Retrieves a personalized list of government schemes a farmer is eligible for.
    """
    all_schemes_data = load_schemes_data(language)
    all_available_schemes = all_schemes_data.get("schemes", [])

    # For Zambian context, show all programs since most are accessible nationwide
    # Sort by relevance to the farmer's profile
    eligible_schemes = []
    other_schemes = []

    for scheme in all_available_schemes:
        if check_eligibility(scheme, farmer_profile):
            eligible_schemes.append(scheme)
        else:
            # Still show them but mark them differently
            other_schemes.append(scheme)

    # Combine: eligible first, then others
    all_filtered = eligible_schemes + other_schemes

    if not all_filtered:
        return {
            "message": "No schemes available",
            "schemes": []
        }

    return {
        "location": {
            "state": state,
            "country": "Zambia"
        },
        "language": language,
        "farmer_profile": farmer_profile,
        "schemes": all_filtered
    }
