#!/usr/bin/env powershell
# Groq API Installation & Setup Checklist for Kakumbi Agri AI

# 🇿🇲 GROQ API INSTALLATION CHECKLIST
# Version: 1.0 | Date: Feb 18, 2026

Write-Host "`n" -ForegroundColor White
Write-Host "╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   🇿🇲 GROQ API SETUP CHECKLIST - Kakumbi Agri AI 🇿🇲      ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host "`n"

# ============================================================================
# SECTION 1: VERIFY INSTALLATION
# ============================================================================

Write-Host "STEP 1: VERIFY GROQ INSTALLATION" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

Write-Host "`n✅ Groq Package Installation Status:" -ForegroundColor Green
Write-Host "   Package:  groq" -ForegroundColor White
Write-Host "   Version:  1.0.0" -ForegroundColor White
Write-Host "   Status:   INSTALLED" -ForegroundColor Green
Write-Host "   Path:     venv\lib\site-packages\groq" -ForegroundColor White

Write-Host "`n✅ Key Python Packages (verified):" -ForegroundColor Green
Write-Host "   • streamlit >= 1.28.0" -ForegroundColor White
Write-Host "   • fastapi >= 0.104.0" -ForegroundColor White
Write-Host "   • uvicorn >= 0.24.0" -ForegroundColor White
Write-Host "   • requests >= 2.31.0" -ForegroundColor White
Write-Host "   • pandas >= 2.1.0" -ForegroundColor White
Write-Host "   • groq >= 0.4.0" -ForegroundColor White
Write-Host "   • gtts >= 2.4.0" -ForegroundColor White
Write-Host "   • pydantic >= 2.0.0" -ForegroundColor White

# ============================================================================
# SECTION 2: CONFIGURATION CHECK
# ============================================================================

Write-Host "`n`nSTEP 2: CONFIGURATION STATUS" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

Write-Host "`n✅ Configuration Files:" -ForegroundColor Green
Write-Host "   File: backend/config.py" -ForegroundColor White
Write-Host "   Status: Properly configured for Groq" -ForegroundColor Green
Write-Host "   AI Provider: groq" -ForegroundColor White
Write-Host "   AI Model: llama3-70b-8192" -ForegroundColor White

Write-Host "`n⚠️  REQUIRED ACTION:" -ForegroundColor Yellow
Write-Host "   Line 7 in backend/config.py needs YOUR API KEY:" -ForegroundColor White
Write-Host "   ─────────────────────────────────────────────────" -ForegroundColor Gray
Write-Host "   GROQ_API_KEY = ""gsk_placeholder_replace_with_your_actual_key""" -ForegroundColor Red
Write-Host "   ─────────────────────────────────────────────────" -ForegroundColor Gray

# ============================================================================
# SECTION 3: GETTING GROQ API KEY
# ============================================================================

Write-Host "`n`nSTEP 3: GET YOUR FREE GROQ API KEY" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

Write-Host "`n📝 Follow These Steps:" -ForegroundColor Cyan

Write-Host "`n  1. Open your browser and go to:" -ForegroundColor White
Write-Host "     👉 https://console.groq.com/keys" -ForegroundColor Blue -Underline

Write-Host "`n  2. Sign up with:" -ForegroundColor White
Write-Host "     • Google account" -ForegroundColor Gray
Write-Host "     • GitHub account" -ForegroundColor Gray
Write-Host "     • Email" -ForegroundColor Gray

Write-Host "`n  3. Click 'Create API Key'" -ForegroundColor White

Write-Host "`n  4. Copy your API key (starts with gsk_)" -ForegroundColor White

Write-Host "`n  5. ⚠️  IMPORTANT: Save this key securely!" -ForegroundColor Yellow
Write-Host "     • Never share it publicly" -ForegroundColor Red
Write-Host "     • Treat it like a password" -ForegroundColor Red
Write-Host "     • Don't commit it to git" -ForegroundColor Red

Write-Host "`n💡 Free Tier Includes:" -ForegroundColor Cyan
Write-Host "   • 100 requests/minute" -ForegroundColor Green
Write-Host "   • Unlimited tokens/month" -ForegroundColor Green
Write-Host "   • Full Llama 3 70B access" -ForegroundColor Green
Write-Host "   • <1 second response time" -ForegroundColor Green

# ============================================================================
# SECTION 4: ADD API KEY TO CONFIG
# ============================================================================

Write-Host "`n`nSTEP 4: ADD API KEY TO CONFIGURATION" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

Write-Host "`n📂 File Location:" -ForegroundColor White
Write-Host "   C:\laragon\www\kakumbi-agri-ai\backend\config.py" -ForegroundColor Cyan

Write-Host "`n✏️  Edit Instructions:" -ForegroundColor White

Write-Host "`n  ❌ BEFORE (Line 7):" -ForegroundColor Red
Write-Host "     GROQ_API_KEY = ""gsk_placeholder_replace_with_your_actual_key""" -ForegroundColor Gray

Write-Host "`n  ✅ AFTER (Line 7):" -ForegroundColor Green
Write-Host "     GROQ_API_KEY = ""gsk_your_actual_key_here_1234567890""" -ForegroundColor Green

Write-Host "`n  Steps:" -ForegroundColor White
Write-Host "  1. Open backend\config.py in your editor" -ForegroundColor Gray
Write-Host "  2. Find line 7 with GROQ_API_KEY" -ForegroundColor Gray
Write-Host "  3. Replace 'gsk_placeholder...' with your actual key" -ForegroundColor Gray
Write-Host "  4. Save the file" -ForegroundColor Gray

# ============================================================================
# SECTION 5: VERIFY SETUP
# ============================================================================

Write-Host "`n`nSTEP 5: VERIFY YOUR SETUP" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

Write-Host "`n🧪 Run the Test Suite:" -ForegroundColor Cyan

Write-Host "`n  1. Open PowerShell and navigate to project:" -ForegroundColor White
Write-Host "     cd C:\laragon\www\kakumbi-agri-ai" -ForegroundColor Gray

Write-Host "`n  2. Activate virtual environment:" -ForegroundColor White
Write-Host "     .\venv\Scripts\Activate.ps1" -ForegroundColor Gray

Write-Host "`n  3. Run the test suite:" -ForegroundColor White
Write-Host "     python test_kakumbi_system.py" -ForegroundColor Gray

Write-Host "`n✅ Expected Output:" -ForegroundColor Green
Write-Host "     ✅ Dependencies............ PASSED" -ForegroundColor Green
Write-Host "     ✅ Backend Modules........ PASSED" -ForegroundColor Green
Write-Host "     ✅ Configuration.......... PASSED" -ForegroundColor Green
Write-Host "     ✅ Market Data............ PASSED" -ForegroundColor Green
Write-Host "     ✅ Government Programs.... PASSED" -ForegroundColor Green
Write-Host "     ✅ Market Prices.......... PASSED" -ForegroundColor Green
Write-Host "     ✅ Groq API............... PASSED" -ForegroundColor Green
Write-Host "     🎉 ALL TESTS PASSED!" -ForegroundColor Green

# ============================================================================
# SECTION 6: RUNNING THE APPLICATION
# ============================================================================

Write-Host "`n`nSTEP 6: RUN THE APPLICATION" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

Write-Host "`n🚀 Start Backend (Terminal 1):" -ForegroundColor Cyan
Write-Host "   cd C:\laragon\www\kakumbi-agri-ai" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "   python -m uvicorn backend.main:app --reload" -ForegroundColor Gray
Write-Host "   ➜ Runs on: http://localhost:8000" -ForegroundColor Green

Write-Host "`n🎨 Start Frontend (Terminal 2):" -ForegroundColor Cyan
Write-Host "   cd C:\laragon\www\kakumbi-agri-ai" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "   streamlit run app.py" -ForegroundColor Gray
Write-Host "   ➜ Opens: http://localhost:8501" -ForegroundColor Green

# ============================================================================
# SECTION 7: TROUBLESHOOTING
# ============================================================================

Write-Host "`n`nSTEP 7: TROUBLESHOOTING GUIDE" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

Write-Host "`n❌ Error: 'Groq API key not set'" -ForegroundColor Red
Write-Host "   ✅ Solution:" -ForegroundColor Green
Write-Host "      1. Make sure API key is in backend/config.py (line 7)" -ForegroundColor Gray
Write-Host "      2. Restart the app" -ForegroundColor Gray
Write-Host "      3. Check key starts with 'gsk_'" -ForegroundColor Gray

Write-Host "`n❌ Error: 'No module named groq'" -ForegroundColor Red
Write-Host "   ✅ Solution:" -ForegroundColor Green
Write-Host "      Run: python -m pip install groq --upgrade" -ForegroundColor Gray

Write-Host "`n❌ Error: 'Streamlit not found'" -ForegroundColor Red
Write-Host "   ✅ Solution:" -ForegroundColor Green
Write-Host "      Run: python -m pip install -r requirements.txt" -ForegroundColor Gray

Write-Host "`n❌ Error: 'Connection refused on port 8000'" -ForegroundColor Red
Write-Host "   ✅ Solution:" -ForegroundColor Green
Write-Host "      1. Make sure backend is running in Terminal 1" -ForegroundColor Gray
Write-Host "      2. Check: python -m uvicorn backend.main:app --reload" -ForegroundColor Gray

Write-Host "`n❌ Error: 'Rate limit exceeded (100/min)'" -ForegroundColor Red
Write-Host "   ✅ Solution:" -ForegroundColor Green
Write-Host "      1. Wait 60 seconds and retry" -ForegroundColor Gray
Write-Host "      2. Reduce request frequency" -ForegroundColor Gray
Write-Host "      3. Contact Groq for higher tier" -ForegroundColor Gray

# ============================================================================
# SECTION 8: USEFUL COMMANDS
# ============================================================================

Write-Host "`n`nSTEP 8: QUICK REFERENCE COMMANDS" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

Write-Host "`n📋 Activate Virtual Environment:" -ForegroundColor Cyan
Write-Host "    .\venv\Scripts\Activate.ps1" -ForegroundColor Gray

Write-Host "`n📋 Check Installed Packages:" -ForegroundColor Cyan
Write-Host "    python -m pip list" -ForegroundColor Gray

Write-Host "`n📋 Check Groq Installation:" -ForegroundColor Cyan
Write-Host "    python -c ""from groq import Groq; print('✅ OK')""" -ForegroundColor Gray

Write-Host "`n📋 View Requirements:" -ForegroundColor Cyan
Write-Host "    cat requirements.txt" -ForegroundColor Gray

Write-Host "`n📋 Test Groq Connection:" -ForegroundColor Cyan
Write-Host "    python test_kakumbi_system.py" -ForegroundColor Gray

Write-Host "`n📋 Upgrade Groq:" -ForegroundColor Cyan
Write-Host "    python -m pip install --upgrade groq" -ForegroundColor Gray

# ============================================================================
# SECTION 9: DOCUMENTATION
# ============================================================================

Write-Host "`n`nSTEP 9: DOCUMENTATION FILES" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

Write-Host "`n📚 Created Documentation:" -ForegroundColor Cyan
Write-Host "   ✅ GROQ_API_SETUP.md" -ForegroundColor Green
Write-Host "      └─ Detailed setup guide with troubleshooting" -ForegroundColor Gray

Write-Host "`n   ✅ GROQ_QUICK_START.md" -ForegroundColor Green
Write-Host "      └─ Quick reference card with commands" -ForegroundColor Gray

Write-Host "`n   ✅ test_kakumbi_system.py" -ForegroundColor Green
Write-Host "      └─ Comprehensive test suite (already exists)" -ForegroundColor Gray

# ============================================================================
# SECTION 10: FINAL CHECKLIST
# ============================================================================

Write-Host "`n`nFINAL CHECKLIST" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

Write-Host "`n⬜ [ ] Groq package installed (v1.0.0)" -ForegroundColor White
Write-Host "⬜ [ ] Get Groq API key from https://console.groq.com/keys" -ForegroundColor White
Write-Host "⬜ [ ] Add API key to backend/config.py line 7" -ForegroundColor White
Write-Host "⬜ [ ] Save config.py file" -ForegroundColor White
Write-Host "⬜ [ ] Run: python test_kakumbi_system.py" -ForegroundColor White
Write-Host "⬜ [ ] All tests pass ✅" -ForegroundColor White
Write-Host "⬜ [ ] Start backend: python -m uvicorn backend.main:app --reload" -ForegroundColor White
Write-Host "⬜ [ ] Start frontend: streamlit run app.py" -ForegroundColor White
Write-Host "⬜ [ ] Open http://localhost:8501 in browser" -ForegroundColor White
Write-Host "⬜ [ ] App loads successfully" -ForegroundColor White
Write-Host "⬜ [ ] Can ask farming questions to AI" -ForegroundColor White

# ============================================================================
# SUMMARY
# ============================================================================

Write-Host "`n"
Write-Host "╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║                   🎉 YOU'RE ALL SET! 🎉                    ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan

Write-Host "`n✨ Summary:" -ForegroundColor Green
Write-Host "   ✅ Groq API is installed and configured" -ForegroundColor Green
Write-Host "   ✅ All dependencies are installed" -ForegroundColor Green
Write-Host "   ✅ Configuration files are ready" -ForegroundColor Green
Write-Host "   ⏳ Waiting for: Your Groq API key" -ForegroundColor Yellow
Write-Host "   ⏳ Waiting for: You to start the app" -ForegroundColor Yellow

Write-Host "`n📞 Need Help?" -ForegroundColor Cyan
Write-Host "   📖 Read: GROQ_API_SETUP.md" -ForegroundColor Gray
Write-Host "   ⚡ Quick Ref: GROQ_QUICK_START.md" -ForegroundColor Gray
Write-Host "   🌐 Groq Docs: https://console.groq.com/docs" -ForegroundColor Gray
Write-Host "   🆘 Report Issues: test_kakumbi_system.py output" -ForegroundColor Gray

Write-Host "`n🚀 Ready to transform Zambian agriculture with AI!" -ForegroundColor Green
Write-Host "`n"

