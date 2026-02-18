# ⚡ GROQ API - Quick Reference

## 🚀 Quick Start (3 Steps)

### 1️⃣ Get API Key
```
Visit: https://console.groq.com/keys
Sign up → Create API Key → Copy (starts with gsk_)
```

### 2️⃣ Add Key to Config
```
File: C:\laragon\www\kakumbi-agri-ai\backend\config.py
Line 7: GROQ_API_KEY = "gsk_your_key_here"
```

### 3️⃣ Test Installation
```powershell
cd C:\laragon\www\kakumbi-agri-ai
.\venv\Scripts\Activate.ps1
python test_kakumbi_system.py
```

---

## 📋 Command Cheat Sheet

### Activate Virtual Environment
```powershell
C:\laragon\www\kakumbi-agri-ai\venv\Scripts\Activate.ps1
```

### Install/Update Groq
```powershell
python -m pip install groq --upgrade
```

### Install All Dependencies
```powershell
python -m pip install -r requirements.txt
```

### Start Backend (Port 8000)
```powershell
python -m uvicorn backend.main:app --reload
```

### Start Frontend (Port 8501)
```powershell
streamlit run app.py
```

### Run Tests
```powershell
python test_kakumbi_system.py
```

### Check Groq Status
```powershell
python -c "from groq import Groq; print('✅ Groq ready')"
```

---

## 📊 Current Status

| Component | Status | Version |
|-----------|--------|---------|
| Groq Package | ✅ Installed | 1.0.0 |
| AI Model | ✅ Configured | llama3-70b-8192 |
| Streamlit | ✅ Installed | Latest |
| FastAPI | ✅ Installed | Latest |
| All Dependencies | ✅ Installed | Latest |

---

## 🔑 API Key Locations to Update

Find and replace `gsk_placeholder_replace_with_your_actual_key` in:

1. ✅ `backend/config.py` - Line 7
2. ✅ Environment variable (optional): `GROQ_API_KEY`
3. ✅ `.streamlit/secrets.toml` (if using Streamlit Cloud)

---

## ⚠️ Important Notes

- **Free Tier Limits:** 100 requests/minute, unlimited tokens/month
- **Never share your API key** - treat it like a password
- **Model Used:** llama3-70b-8192 (best for agriculture)
- **Support:** https://status.groq.com

---

## 🆘 If Something Goes Wrong

### Reinstall Everything
```powershell
# Remove old virtual environment
rmdir /s C:\laragon\www\kakumbi-agri-ai\venv

# Create new virtual environment
python -m venv venv

# Activate and install
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Check What's Installed
```powershell
python -m pip list | findstr groq
```

### Verify Python Version
```powershell
python --version  # Should be 3.8+
```

---

## 📞 Support Links

- **Groq Docs:** https://console.groq.com/docs
- **Get API Key:** https://console.groq.com/keys
- **Check Status:** https://status.groq.com
- **Pricing:** https://groq.com/pricing/

---

**Setup Date:** Feb 18, 2026 | **Status:** ✅ Ready

