# backend/features/location_info.py

# Zambian Agro-Climatic Zones and Recommended Crops
# Based on Natural Regions and rainfall patterns
ZAMBIA_ACZ_MAP = {
    # Lusaka Province - Region IIb (Natural Region IIb): Sub-humid, Maize belt
    "lusaka": {
        "name": "Lusaka Province - Natural Region IIb (Sub-humid Maize Belt)",
        "crops": ["Maize", "Soybean", "Cotton", "Groundnuts", "Tobacco"]
    },

    # Copperbelt Province - Region IIa: Semi-arid, mining region
    "copperbelt": {
        "name": "Copperbelt Province - Natural Region IIa (Semi-arid)",
        "crops": ["Maize", "Cassava", "Sweet Potato", "Soybean", "Beans"]
    },

    # Eastern Province - Region IIa/IIb: Semi-arid to sub-humid
    "eastern": {
        "name": "Eastern Province - Natural Region IIa/IIb (Semi-arid to Sub-humid)",
        "crops": ["Tobacco", "Groundnuts", "Maize", "Soybean", "Beans"]
    },

    # Northern Province - Region IIb/I: Wetter region, suitable for cotton
    "northern": {
        "name": "Northern Province - Natural Region IIb/I (Sub-humid to Humid)",
        "crops": ["Cotton", "Maize", "Groundnuts", "Cassava", "Beans"]
    },

    # Southern Province - Region IIa/I: Semi-arid to humid
    "southern": {
        "name": "Southern Province - Natural Region IIa/I (Semi-arid to Humid)",
        "crops": ["Maize", "Sorghum", "Millet", "Cowpeas", "Cotton"]
    },

    # Western Province - Region I: Wet region, low population
    "western": {
        "name": "Western Province - Natural Region I (Humid)",
        "crops": ["Maize", "Cotton", "Cassava", "Groundnuts", "Soybean"]
    },

    # Central Province - Region IIb: Sub-humid, central maize belt
    "central": {
        "name": "Central Province - Natural Region IIb (Sub-humid Maize Belt)",
        "crops": ["Maize", "Soybean", "Wheat", "Sunflower", "Groundnuts"]
    },

    # North Western Province - Region I: Wet region, low density
    "north western": {
        "name": "North Western Province - Natural Region I (Humid)",
        "crops": ["Maize", "Cotton", "Cassava", "Groundnuts", "Soybean"]
    },

    # Muchinga Province - Region IIa/IIb: Semi-arid to sub-humid
    "muchinga": {
        "name": "Muchinga Province - Natural Region IIa/IIb (Semi-arid to Sub-humid)",
        "crops": ["Cassava", "Maize", "Groundnuts", "Soybean", "Beans"]
    },

    # Luapula Province - Region I: Wet region
    "luapula": {
        "name": "Luapula Province - Natural Region I (Humid)",
        "crops": ["Cassava", "Maize", "Cotton", "Groundnuts", "Beans"]
    }
}

def get_agro_climatic_zone_info(city: str, state: str):
    """
    Looks up all information for a given city/district in Zambia.
    """
    if state.lower() in ["zambia", "lusaka", "copperbelt", "eastern", "northern", "southern", "western", "central", "north western", "muchinga", "luapula"]:
        # Return the zone's dictionary for the region
        return ZAMBIA_ACZ_MAP.get(state.lower())
    elif city.lower() in ZAMBIA_ACZ_MAP:
        # Also support city names as fallback
        return ZAMBIA_ACZ_MAP.get(city.lower())

    return None

def get_recommended_crops(city: str, state: str):
    """
    Returns a list of recommended crops for a given Zambian location.
    """
    zone_info = get_agro_climatic_zone_info(city, state)
    if zone_info and "crops" in zone_info:
        return zone_info["crops"]
    
    # Return a default list if the location is not found
    return ["Maize", "Soybean", "Groundnuts", "Cotton", "Beans"]

def get_agro_climatic_zone_name(city: str, state: str):
    """
    Returns just the name of the Agro-Climatic Zone for Zambia.
    """
    zone_info = get_agro_climatic_zone_info(city, state)
    if zone_info and "name" in zone_info:
        return zone_info["name"]
    
    return f"Zambian {state} Province"

