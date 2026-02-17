# KrishiMitra - Setup and Installation Guide

## Overview
KrishiMitra is an AI-powered farming assistant for Indian farmers, providing expert crop diagnosis, disease detection, government schemes, mandi prices, and multilingual support.

## System Requirements
- Python 3.8 or higher
- Windows/Linux/macOS
- Active internet connection for API calls

## Installation Steps

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API Keys
Edit `backend/config.py` and ensure your API keys are set:
- `WEATHER_API_KEY` - OpenWeatherMap API
- `GEMINI_API_KEY` - Google Gemini AI API
- `DATA_GOV_API_KEY` - India Data Gov API

### 3. Start the Application

#### Option A: Using Startup Scripts (Recommended)

**Windows (Batch File):**
```bash
start.bat
```

**Windows (PowerShell):**
```powershell
.\start.ps1
```

#### Option B: Manual Startup

**Terminal 1 - Start Backend:**
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 - Start Frontend:**
```bash
streamlit run app.py
```

### 4. Access the Application
- **Frontend UI**: http://localhost:8501
- **Backend API**: http://127.0.0.1:8000
- **API Docs**: http://127.0.0.1:8000/docs

## Features

### 1. Expert Diagnosis & Productivity Plan
- AI-powered crop diagnosis
- Multi-language support (9 Indian languages)
- Actionable farming recommendations
- Audio output for advice

### 2. Mandi Prices
- Live commodity prices from Indian mandis
- State-wise price comparison

### 3. Crop Health Monitoring
- Disease detection from crop images
- Pest identification

### 4. Government Schemes
- Personalized scheme recommendations
- State-specific schemes
- Farmer profile-based filtering

### 5. Crop Recommendations
- Agro-climatic zone-based suggestions
- Region-specific crop advice

## Supported Languages
- English (en)
- हिन्दी - Hindi (hi)
- বাংলা - Bengali (bn)
- తెలుగు - Telugu (te)
- मराठी - Marathi (mr)
- தமிழ் - Tamil (ta)
- ગુજરાતી - Gujarati (gu)
- ಕನ್ನಡ - Kannada (kn)
- ਪੰਜਾਬੀ - Punjabi (pa)

## Troubleshooting

### Backend Connection Error
**Problem**: Frontend shows "Connection Error"
**Solution**: 
1. Ensure backend is running on port 8000
2. Check if `http://127.0.0.1:8000` is accessible
3. Verify API keys in `backend/config.py`

### Import Errors
**Problem**: ModuleNotFoundError
**Solution**: 
```bash
pip install -r requirements.txt
```

### Port Already in Use
**Problem**: Port 8000 or 8501 is busy
**Solution**:
- Stop other applications using these ports
- Or modify ports in startup commands

### API Timeout
**Problem**: Requests timeout
**Solution**:
- Check internet connection
- Verify API keys are valid
- Increase timeout in app.py (currently 60 seconds)

## Project Structure
```
KrishiMitra.py-main/
├── app.py                          # Streamlit frontend
├── requirements.txt                # Python dependencies
├── start.bat / start.ps1          # Startup scripts
├── backend/
│   ├── main.py                    # FastAPI backend
│   ├── config.py                  # API keys configuration
│   ├── features/                  # Feature modules
│   │   ├── agri_advisor.py
│   │   ├── chatbot.py
│   │   ├── disease_detection.py
│   │   ├── govt_schemes.py
│   │   ├── location_info.py
│   │   ├── mandi_prices.py
│   │   ├── productivity_booster.py
│   │   ├── rule_engine.py
│   │   ├── tts.py
│   │   └── weather.py
│   └── data/                      # JSON data files
│       ├── agri_knowledge.json
│       ├── crop_conditions.json
│       ├── govt_schemes_en.json
│       ├── govt_schemes_hi.json
│       └── mandi_prices.json
```

## API Endpoints

### GET /api/v1/weather
Get weather data for a location
- Params: `city`, `state`

### GET /api/v1/agri_advice
Get agricultural advice
- Params: `city`, `state`, `crop`, `crop_stage`, `lang`

### POST /api/v1/expert_advice
Get expert diagnosis and productivity plan
- Body: `crop`, `crop_stage`, `problem_description`, `goal`, `lang`

### GET /api/v1/mandi_prices
Get mandi prices for commodities
- Params: `state`, `commodity`

### POST /api/v1/detect_disease
Detect crop disease from image
- Body: Image file upload

### POST /api/v1/govt_schemes
Get personalized government schemes
- Body: Farmer profile, `state`, `lang`

### POST /api/v1/chatbot
Chat with AI farming assistant
- Body: `user_message`, `history`, `language`

## Support
For issues or questions, check the troubleshooting section or review error logs in the terminal.

## License
Educational/Research Project

