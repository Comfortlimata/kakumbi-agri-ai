# backend/features/disease_detection.py
from fastapi import UploadFile
import time

# Zambian crop disease database — cause, organic, chemical, prevention
ZAMBIAN_DISEASE_DATABASE = {
    "maize_grey_leaf_spot": {
        "detected_disease": "Maize Grey Leaf Spot",
        "crop": "Maize",
        "confidence_score": 0.89,
        "cause": "Caused by the fungus Cercospora zeae-maydis. Spreads rapidly in high humidity and wet conditions, especially when plants are close together.",
        "organic_remedies": [
            "Remove and bury heavily infected leaves to reduce spore spread.",
            "Improve air circulation by thinning out overcrowded plants.",
            "Rotate crops — do not plant maize in the same field two seasons in a row.",
            "Apply compost to improve plant health and natural resistance."
        ],
        "chemical_solutions": [
            "Apply Amistar (Azoxystrobin) fungicide at first sign of disease.",
            "Use Tilt (Propiconazole) — available at ZamSeed or Omnia agro-dealers.",
            "Follow label instructions strictly. Do not spray if heavy rain expected in 24 hours."
        ],
        "prevention": "Plant resistant varieties like SC403 or DKC8033. Plant at correct spacing (90cm x 25cm). Scout fields every week during rainy season.",
        "zambian_regions": ["Central", "Eastern", "Lusaka", "Copperbelt"]
    },
    "fall_armyworm": {
        "detected_disease": "Fall Armyworm (Spodoptera frugiperda)",
        "crop": "Maize",
        "confidence_score": 0.94,
        "cause": "Invasive moth pest that lays eggs on maize leaves. Caterpillars eat leaves, growing point, and cobs. Major threat during rainy season (November-April) across all Zambian provinces.",
        "organic_remedies": [
            "Spray neem extract (crush 500g neem seeds, soak overnight, filter and spray into the whorl).",
            "Mix wood ash with fine sand and pour into the maize whorl to kill young caterpillars.",
            "Hand-pick caterpillars early in the morning when they are most active.",
            "Encourage natural predators — avoid unnecessary spraying that kills beneficial insects."
        ],
        "chemical_solutions": [
            "Spray Coragen (Chlorantraniliprole) into the whorl — highly effective, safe for natural enemies.",
            "Use Ampligo (Lambda-cyhalothrin + Chlorantraniliprole) for severe infestations.",
            "Karate (Lambda-cyhalothrin) is a cheaper option but kills beneficial insects.",
            "Products available at ZamSeed, Tinotech, and Omnia agro-dealers across Zambia."
        ],
        "prevention": "Scout fields every 3-4 days from seedling stage. Plant early (by mid-November) to reduce pressure. Report outbreaks to your local Agricultural Camp Officer.",
        "zambian_regions": ["All provinces — nationwide pest"]
    },
    "cassava_mosaic": {
        "detected_disease": "Cassava Mosaic Virus (CMV)",
        "crop": "Cassava",
        "confidence_score": 0.91,
        "cause": "Viral disease spread by whiteflies (Bemisia tabaci). Infected stem cuttings also spread the virus. Very common in Luapula, Northern, and Eastern Province.",
        "organic_remedies": [
            "Uproot and burn infected plants immediately — do not leave them in the field.",
            "Only use clean, healthy stem cuttings from disease-free plants.",
            "Plant resistant varieties: Mweru, Bangweulu, Chila, Nalumino.",
            "Intercrop with other plants to reduce whitefly pressure."
        ],
        "chemical_solutions": [
            "Control whitefly population with Imidacloprid-based insecticides.",
            "There is no cure for the virus itself — prevention through clean planting material is key."
        ],
        "prevention": "Always source certified disease-free cuttings from ZARI or trusted nurseries. Roguing (removing infected plants early) is the most important control measure.",
        "zambian_regions": ["Luapula", "Northern", "Muchinga", "Eastern"]
    },
    "groundnut_rosette": {
        "detected_disease": "Groundnut Rosette Virus",
        "crop": "Groundnuts",
        "confidence_score": 0.87,
        "cause": "Viral disease spread by aphids (Aphis craccivora). Causes severe stunting, yellow-green mottling and bushy appearance. Can cause total crop loss if not controlled early.",
        "organic_remedies": [
            "Plant early (November-December) to avoid peak aphid season.",
            "Intercrop groundnuts with cereals like maize or sorghum to reduce aphid spread.",
            "Remove and burn infected plants as soon as you see symptoms.",
            "Maintain field hygiene — destroy old crop debris that harbours aphids."
        ],
        "chemical_solutions": [
            "Dress seed with Gaucho (Imidacloprid) before planting to protect seedlings from aphids.",
            "Spray Dimethoate or Chlorpyrifos at first sign of aphid infestation.",
            "Products available at local agro-dealers and ZNFU cooperative outlets."
        ],
        "prevention": "Plant resistant varieties where available. Plant at recommended density (45cm x 15cm). Scout weekly for aphid colonies, especially on growing tips.",
        "zambian_regions": ["Eastern", "Central", "Southern", "Lusaka"]
    },
    "maize_streak_virus": {
        "detected_disease": "Maize Streak Virus (MSV)",
        "crop": "Maize",
        "confidence_score": 0.88,
        "cause": "Viral disease transmitted by leafhoppers (Cicadulina species). Causes distinctive yellow streaks along leaf veins. Young plants infected before 3 weeks old suffer most damage.",
        "organic_remedies": [
            "Remove and destroy heavily infected seedlings immediately.",
            "Reduce leafhopper habitats by removing grass weeds around the field.",
            "Plant on time in November to avoid peak leafhopper season."
        ],
        "chemical_solutions": [
            "Control leafhoppers with Karate (Lambda-cyhalothrin) spray.",
            "Seed dressing with Gaucho (Imidacloprid) provides early protection.",
            "No cure once plant is infected — remove and replant with clean seed."
        ],
        "prevention": "Plant MSV-resistant varieties (SC403, DKC8033 have some tolerance). Early planting reduces risk significantly. Keep field edges clear of grass where leafhoppers breed.",
        "zambian_regions": ["All provinces"]
    },
    "soybean_rust": {
        "detected_disease": "Asian Soybean Rust (Phakopsora pachyrhizi)",
        "crop": "Soybean",
        "confidence_score": 0.90,
        "cause": "Fungal disease causing small tan/brown pustules on lower leaf surfaces. Spreads fast in warm, humid conditions. Can reduce yield by 40-80% if untreated.",
        "organic_remedies": [
            "Plant early (November) so crop matures before worst rust pressure.",
            "Remove infected leaves and dispose of away from field.",
            "Improve air circulation through proper plant spacing (45cm x 5cm).",
            "Avoid overhead irrigation which increases leaf wetness."
        ],
        "chemical_solutions": [
            "Apply Amistar Top (Azoxystrobin + Difenoconazole) at first sign — available at Omnia and Yara.",
            "Use Opera (Pyraclostrobin + Epoxiconazole) for severe cases.",
            "Spray at 14-day intervals if conditions favour disease. Do not wait until disease is advanced."
        ],
        "prevention": "Use resistant varieties where available. Scout lower leaves every 7 days from flowering. Record first appearance date each season to plan next year's spray programme.",
        "zambian_regions": ["Eastern", "Central", "Lusaka", "Southern"]
    }
}

def simulate_disease_detection(image: UploadFile):
    """
    Simulates running a disease detection ML model on a crop image.
    Returns Zambia-specific disease data including cause, organic remedy,
    chemical solution, and prevention advice.

    In production, this would use a trained TensorFlow/PyTorch model
    fine-tuned on Zambian crop disease images.
    """
    print(f"Analysing image: {image.filename} | Type: {image.content_type}")

    # Simulate model processing delay
    time.sleep(2)

    # Mock detection — in production, model predicts disease key
    detected_key = "fall_armyworm"
    disease_data = ZAMBIAN_DISEASE_DATABASE.get(detected_key, {})

    result = {
        "detected_disease": disease_data.get("detected_disease", "Unknown"),
        "crop": disease_data.get("crop", "Unknown"),
        "confidence_score": disease_data.get("confidence_score", 0.0),
        "cause": disease_data.get("cause", "Cause not available in database."),
        "organic_remedies": disease_data.get("organic_remedies", []),
        "chemical_solutions": disease_data.get("chemical_solutions", []),
        "prevention": disease_data.get("prevention", "Prevention info not available."),
        "zambian_regions_affected": disease_data.get("zambian_regions", []),
        "data_source": "Kakumbi Zambia Agricultural Database",
        "disclaimer": "Always consult your local Agricultural Camp Officer for confirmation before applying treatments."
    }

    return result

