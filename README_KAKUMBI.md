# 🇿🇲 Kakumbi Agri AI - Zambian Agriculture Assistant

## Overview

**Kakumbi Agri AI** is an AI-powered farming assistant specifically designed for Zambian farmers. It provides expert agricultural advice, market prices, weather-based recommendations, and government program information - all tailored to Zambian crops, climate, and farming practices.

### Key Features

✅ **Expert Diagnosis** - AI-powered crop problem diagnosis and solutions  
✅ **Market Prices** - Live prices for Zambian crops across provinces  
✅ **Weather Integration** - Real-time weather data for Zambian cities  
✅ **Multi-Language** - English, Bemba (iciBemba), and Nyanja (Chichewa)  
✅ **Government Programs** - Information on FISP, CEEC, and other schemes  
✅ **Zambian Context** - Focused on maize, tobacco, cotton, cassava, and more  
✅ **Free AI** - Powered by Groq (no cost, fast responses)

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Git (optional)
- Groq API key (free - get from https://console.groq.com/keys)

### Installation

1. **Navigate to project folder:**
```powershell
cd C:\laragon\www\kakumbi-agri-ai
```

2. **Install dependencies:**
```powershell
pip install -r requirements.txt
```

3. **Configure Groq API Key:**

Open `backend/config.py` and replace the placeholder:
```python
GROQ_API_KEY = "gsk_your_actual_groq_api_key_here"
```

To get your free Groq API key:
- Visit: https://console.groq.com/keys
- Sign up with GitHub or email
- Create new API key
- Copy and paste into config.py

4. **Test the system:**
```powershell
python test_kakumbi_system.py
```

5. **Start the backend:**
```powershell
python -m uvicorn backend.main:app --reload
```

6. **Start the frontend** (in a new terminal):
```powershell
streamlit run app.py
```

7. **Open in browser:**
```
http://localhost:8501
```

---

## 🌾 Zambian Crops Supported

- **Main Crops:** Maize, Tobacco, Cotton, Cassava, Sweet Potato
- **Legumes:** Groundnuts, Soybean, Beans, Cowpeas
- **Cereals:** Wheat, Rice, Sorghum, Millet, Sunflower

---

## 🗺️ Provinces Covered

- Central
- Copperbelt
- Eastern
- Luapula
- Lusaka
- Muchinga
- Northern
- North-Western
- Southern
- Western

---

## 💬 Languages

- **English** - Full support
- **Bemba (iciBemba)** - Basic translations
- **Nyanja (Chichewa)** - Basic translations

*Note: More translations can be added in `app.py`*

---

## 📊 Features Breakdown

### 1. Expert Diagnosis Tab

- Select your crop from Zambian varieties
- Choose current growth stage
- Describe the problem you're facing
- Set your farming goal
- Get AI-powered diagnosis with:
  - Problem identification
  - Organic solutions
  - Chemical solutions (with local product names)
  - Productivity tips for Zambian conditions

### 2. Market Prices Tab

- View current market prices in Kwacha (K)
- Filter by province and commodity
- See best rates across markets
- Data from Zambian markets including:
  - Soweto Market (Lusaka)
  - Chipata Market (Eastern)
  - Choma Market (Southern)
  - And many more...

### 3. Crop Health Tab

- Upload crop images for disease detection
- Get instant diagnosis
- Receive treatment recommendations

### 4. Government Programs Tab

- Information on FISP (Farmer Input Support Programme)
- CEEC loans and grants
- ZNFU support programs
- Conservation agriculture initiatives
- Irrigation support
- Weather insurance

### 5. Crop Recommendations Tab

- Get crop suggestions based on location
- Agro-climatic zone information
- Weather-based planting advice

---

## 🔧 Technical Stack

- **Frontend:** Streamlit
- **Backend:** FastAPI
- **AI Model:** Groq (llama3-70b-8192)
- **Weather API:** OpenWeatherMap
- **Database:** CSV files for market data
- **Languages:** Python

---

## 📁 Project Structure

```
kakumbi-agri-ai/
├── app.py                          # Main Streamlit UI
├── backend/
│   ├── config.py                   # Configuration (Groq API key, Zambian settings)
│   ├── main.py                     # FastAPI backend
│   ├── features/
│   │   ├── chatbot.py             # AI chatbot (Groq-powered)
│   │   ├── productivity_booster.py # Expert advice (Groq-powered)
│   │   ├── agri_advisor.py        # Weather-based advice (Groq-powered)
│   │   ├── mandi_prices.py        # Zambian market prices
│   │   ├── weather.py             # Weather data
│   │   ├── disease_detection.py   # Crop disease detection
│   │   ├── govt_schemes.py        # Government programs
│   │   └── ...
│   └── data/
│       ├── zambian_markets.csv    # Market price data
│       ├── zambian_programs.json  # Government programs data
│       └── agri_knowledge.json    # Agricultural knowledge base
├── requirements.txt                # Python dependencies
├── test_kakumbi_system.py         # System test suite
└── README_KAKUMBI.md              # This file
```

---

## 🔑 Configuration

All Zambian-specific settings are in `backend/config.py`:

```python
# AI Configuration
GROQ_API_KEY = "your_key_here"
AI_MODEL = "llama3-70b-8192"

# Zambian Defaults
DEFAULT_CITY = "Lusaka"
CURRENCY = "K"  # Kwacha

# Seasons
RAINY_SEASON = "November-April"
DRY_SEASON = "May-October"

# Crops, Provinces, Languages
ZAMBIAN_CROPS = [...]
ZAMBIAN_PROVINCES = [...]
ZAMBIAN_LANGUAGES = {...}
```

---

## 🧪 Testing

Run the comprehensive test suite:

```powershell
python test_kakumbi_system.py
```

This will test:
- ✅ Groq API connection
- ✅ Backend modules
- ✅ Configuration
- ✅ Market data files
- ✅ Government programs data
- ✅ All dependencies

---

## 📈 Adding More Data

### Adding Market Prices

Edit `backend/data/zambian_markets.csv`:

```csv
Crop,Market,Province,Price_per_kg_ZMW,Date,Unit
Maize,New Market,Lusaka,8.70,2026-02-18,kg
```

### Adding Government Programs

Edit `backend/data/zambian_programs.json`:

```json
{
  "NEW_PROGRAM": {
    "name": "Program Name",
    "description": "Program description",
    "eligibility": "Who can apply",
    "benefit": "What you get",
    "contact": "How to apply"
  }
}
```

### Adding Translations

Edit `app.py` - add new language code in `translations` dictionary:

```python
"to": {  # Tonga
    "header": "🇿🇲 Kakumbi Agri AI",
    "subheader": "Cibaka ca mulimi mu Zambia",
    # ... more translations
}
```

---

## 🛠️ Troubleshooting

### Error: "Invalid API Key"

**Solution:**
- Check your Groq API key in `backend/config.py`
- Key should start with `gsk_`
- Get a new key from https://console.groq.com/keys

### Error: "Module 'groq' not found"

**Solution:**
```powershell
pip install groq
```

### Backend won't start

**Solution:**
```powershell
# Check for errors
python -c "from backend.main import app; print('OK')"

# If port 8000 is busy, use different port
python -m uvicorn backend.main:app --port 8001
```

### No market data showing

**Solution:**
- Ensure `backend/data/zambian_markets.csv` exists
- Check file has correct format
- Restart backend

---

## 🌟 Key Differences from Original

| Feature | Original (India) | Kakumbi (Zambia) |
|---------|------------------|------------------|
| **Name** | KrishiMitra | Kakumbi Agri AI |
| **Flag** | 🇮🇳 | 🇿🇲 |
| **AI** | Gemini (Paid) | Groq (FREE) |
| **Currency** | ₹ (Rupee) | K (Kwacha) |
| **Main Crop** | Rice, Wheat | Maize, Tobacco |
| **Languages** | Hindi, Bengali, etc. | English, Bemba, Nyanja |
| **Markets** | Indian Mandis | Zambian Markets |
| **Programs** | PM-KISAN, etc. | FISP, CEEC |
| **Seasons** | Monsoon | Rainy/Dry |

---

## 🚀 Deployment Options

### Option 1: Streamlit Cloud (Recommended - FREE)

1. Push code to GitHub
2. Visit https://share.streamlit.io
3. Connect your GitHub repository
4. Deploy!

Your app will be live at: `https://your-username-kakumbi-agri-ai.streamlit.app`

### Option 2: Railway.app (FREE for students)

1. Push to GitHub
2. Sign up at railway.app
3. Deploy from GitHub
4. Get custom domain

### Option 3: Local Network

1. Find your local IP: `ipconfig`
2. Start app: `streamlit run app.py --server.address 0.0.0.0`
3. Access from other devices: `http://YOUR_IP:8501`

---

## 📞 Support & Resources

### Get Groq API Key
- https://console.groq.com/keys

### Zambian Agriculture Resources
- Ministry of Agriculture: https://www.agriculture.gov.zm
- ZNFU: https://www.znfu.org.zm
- CEEC: https://www.ceec.org.zm

### Technical Documentation
- Streamlit: https://docs.streamlit.io
- FastAPI: https://fastapi.tiangolo.com
- Groq: https://console.groq.com/docs

---

## 📝 License

This project is adapted from KrishiMitra for Zambian agricultural context.

---

## 🙏 Acknowledgments

- Original KrishiMitra project
- Groq for free AI API
- Zambian Ministry of Agriculture
- ZNFU and farming communities

---

## 📧 Contact

For issues, suggestions, or contributions, please create an issue in the GitHub repository.

---

**Made with ❤️ for Zambian Farmers 🇿🇲🌽**

Last Updated: February 18, 2026

