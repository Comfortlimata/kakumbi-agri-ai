# 🇿🇲 Groq API Setup Guide for Kakumbi Agri AI

## Overview
Kakumbi Agri AI uses the **Groq API** (free tier) instead of Google Gemini for AI-powered farming advice. This guide walks you through the complete installation and setup process.

---

## ✅ Installation Steps

### Step 1: Get Your Groq API Key (2 minutes)

1. **Go to Groq Console:**
   - Open: https://console.groq.com/keys
   - Sign up with Google/GitHub if you don't have an account

2. **Create an API Key:**
   - Click "Create API Key"
   - Copy the key (it starts with `gsk_...`)
   - Keep it safe! Don't share it publicly

3. **Note:** Groq's free tier includes:
   - 100 requests/minute
   - Unlimited tokens per month
   - Full access to Llama 3 70B model

---

### Step 2: Install Groq Package (Already Done ✅)

The Groq package is already installed in your virtual environment:

```bash
# Already installed: groq>=0.4.0 (version 1.0.0)
# Location: C:\laragon\www\kakumbi-agri-ai\venv\lib\site-packages\groq
```

**If you ever need to reinstall:**
```powershell
C:\laragon\www\kakumbi-agri-ai\venv\Scripts\python.exe -m pip install groq --upgrade
```

---

### Step 3: Add Your API Key to Configuration

1. **Open the config file:**
   ```
   C:\laragon\www\kakumbi-agri-ai\backend\config.py
   ```

2. **Find this line (Line 7):**
   ```python
   GROQ_API_KEY = "gsk_placeholder_replace_with_your_actual_key"
   ```

3. **Replace with your actual key:**
   ```python
   GROQ_API_KEY = "gsk_xxxxxxxxxxxxxxxxxxxxxx"  # Your actual key
   ```

4. **Save the file**

---

### Step 4: Verify Installation

Run the test suite to verify everything is working:

```powershell
# Navigate to project directory
cd C:\laragon\www\kakumbi-agri-ai

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run tests
python test_kakumbi_system.py
```

**Expected Output:**
```
✅ Dependencies............ ✅ PASSED
✅ Backend Modules........ ✅ PASSED
✅ Configuration.......... ✅ PASSED
✅ Market Data............ ✅ PASSED
✅ Government Programs.... ✅ PASSED
✅ Market Prices Function. ✅ PASSED
✅ Groq API............... ✅ PASSED

🎉 ALL TESTS PASSED! System is ready!
```

---

## 🚀 Running the Application

### Step 1: Start Backend API

```powershell
# Keep virtual environment activated
cd C:\laragon\www\kakumbi-agri-ai

# Start FastAPI backend
python -m uvicorn backend.main:app --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

Backend will be at: `http://localhost:8000`

---

### Step 2: Start Frontend (New PowerShell Terminal)

```powershell
# Open NEW PowerShell window
cd C:\laragon\www\kakumbi-agri-ai
.\venv\Scripts\Activate.ps1

# Start Streamlit
streamlit run app.py
```

**Expected Output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
```

Frontend will be at: `http://localhost:8501`

---

## 📦 Installed Packages & Versions

```
✅ groq (1.0.0) - Groq AI API client
✅ streamlit (latest) - Web UI framework
✅ fastapi (latest) - Backend API framework
✅ uvicorn (latest) - ASGI server
✅ requests (latest) - HTTP library
✅ pandas (latest) - Data analysis
✅ pydantic (latest) - Data validation
✅ python-multipart (latest) - Form handling
✅ gtts (latest) - Text-to-speech
```

**View full list:**
```powershell
C:\laragon\www\kakumbi-agri-ai\venv\Scripts\python.exe -m pip list
```

---

## 🧪 Testing Individual Features

### Test Groq Connection:
```powershell
$env:PYTHONPATH = "C:\laragon\www\kakumbi-agri-ai"
C:\laragon\www\kakumbi-agri-ai\venv\Scripts\python.exe test_kakumbi_system.py
```

### Test Import Groq in Python:
```powershell
C:\laragon\www\kakumbi-agri-ai\venv\Scripts\python.exe -c "from groq import Groq; print('✅ Groq imported successfully')"
```

### Quick API Test:
```powershell
# Start with backend running, then test in PowerShell
$response = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
$response | ConvertTo-Json
```

---

## 🔧 Troubleshooting

### Issue: "Groq API key not set"
**Solution:**
```python
# backend/config.py - Make sure line 7 has your actual key:
GROQ_API_KEY = "gsk_your_actual_key_here"
```

### Issue: "ModuleNotFoundError: No module named 'groq'"
**Solution:**
```powershell
C:\laragon\www\kakumbi-agri-ai\venv\Scripts\python.exe -m pip install groq --upgrade
```

### Issue: "Streamlit not found"
**Solution:**
```powershell
C:\laragon\www\kakumbi-agri-ai\venv\Scripts\python.exe -m pip install streamlit --upgrade
```

### Issue: API Rate Limit
**Info:** Groq free tier allows 100 requests/minute. If you exceed this:
- Wait a minute before retrying
- Consider adding request throttling
- Contact Groq for higher limits

---

## 📚 Files Using Groq API

These files have been configured to use Groq:

```
✅ backend/config.py          - API key and model configuration
✅ backend/features/chatbot.py - Groq-powered chatbot
✅ backend/features/agri_advisor.py - Groq-powered farming advice
✅ backend/features/productivity_booster.py - Groq crop recommendations
```

---

## 🌍 Groq Model Information

**Current Model:** `llama3-70b-8192`

**Why Llama 3 70B?**
- Free tier available
- Excellent for instruction following
- Great for agriculture domain knowledge
- Supports 8192 token context window
- Fast response times

**Alternative Models (also free):**
- `mixtral-8x7b-32768` - Faster but lower quality
- `gemma-7b-it` - Lightweight, good for simple queries

---

## 📖 Useful Links

| Resource | Link |
|----------|------|
| Groq Console | https://console.groq.com |
| API Keys | https://console.groq.com/keys |
| Documentation | https://console.groq.com/docs |
| Pricing | https://groq.com/pricing/ |
| Status Page | https://status.groq.com |

---

## ✨ Next Steps

1. ✅ Add your Groq API key to `backend/config.py`
2. ✅ Run `python test_kakumbi_system.py` to verify
3. ✅ Start backend: `python -m uvicorn backend.main:app --reload`
4. ✅ Start frontend: `streamlit run app.py`
5. ✅ Open browser to `http://localhost:8501`

---

## 📝 Version Info

- **Groq Package:** 1.0.0
- **Groq Model:** llama3-70b-8192
- **Setup Date:** February 18, 2026
- **Status:** ✅ Ready for Production

---

**Last Updated:** February 18, 2026
**Project:** Kakumbi Agri AI 🇿🇲

