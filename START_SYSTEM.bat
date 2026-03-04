@echo off
chcp 65001 >nul 2>&1
color 0A
title Kakumbi Agri AI - Full System Launcher
cd /d C:\laragon\www\kakumbi-agri-ai
set PYTHONWARNINGS=ignore
set API_PORT=8000
set APP_PORT=8502
set ADMIN_PORT=8503
set PROJECT_DIR=C:\laragon\www\kakumbi-agri-ai
cls

echo.
echo  ============================================================
echo   K A K U M B I   A G R I   A I  -  Full System Launcher
echo   v2.0  ^|  Smart Farming Platform
echo  ============================================================
echo.

REM ── STEP 1: Self-healing environment fix ─────────────────────
echo  [1/4] Running self-healing environment check...
echo        (pins bcrypt, repairs JSON, unlocks accounts, verifies DB)
python fix_environment.py --force-unlock
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo.
    echo  [ERROR] Environment fix FAILED. See errors above.
    echo  Try running EMERGENCY_FIX.bat first then retry.
    echo.
    pause
    exit /b 1
)

REM ── STEP 2: Quick import test ─────────────────────────────────
echo  [2/4] Running quick import test...
python -W ignore test_startup.py
if %ERRORLEVEL% NEQ 0 (
    color 0E
    echo.
    echo  [WARN] Import test had issues. Check output above.
    echo  Continuing anyway...
    echo.
    timeout /t 3 /nobreak >nul
)

REM ── STEP 3: Launch Backend API ───────────────────────────────
echo.
echo  [3/4] Starting Backend API on port %API_PORT%...
start "Kakumbi API" cmd /k "chcp 65001 >nul && cd /d %PROJECT_DIR% && set PYTHONWARNINGS=ignore && python -W ignore -m uvicorn backend.main:app --port %API_PORT% --log-level warning"
echo  [OK] API starting...
timeout /t 5 /nobreak >nul

REM ── STEP 4: Launch Frontend + Admin ──────────────────────────
echo.
echo  [4/4] Starting Frontend App on port %APP_PORT%...
start "AgriTech UI" cmd /k "chcp 65001 >nul && cd /d %PROJECT_DIR% && set PYTHONWARNINGS=ignore && python -W ignore -m streamlit run app_transformed.py --server.port %APP_PORT% --server.headless true"

echo  Starting Admin Dashboard on port %ADMIN_PORT%...
start "Kakumbi Admin" cmd /k "chcp 65001 >nul && cd /d %PROJECT_DIR% && set PYTHONWARNINGS=ignore && python -W ignore -m streamlit run admin_app.py --server.port %ADMIN_PORT% --server.headless true"

echo.
echo  ============================================================
echo   ALL SERVICES LAUNCHED
echo   Backend API      :  http://localhost:%API_PORT%
echo   Frontend App     :  http://localhost:%APP_PORT%
echo   Admin Dashboard  :  http://localhost:%ADMIN_PORT%
echo   API Docs         :  http://localhost:%API_PORT%/docs
echo   ─────────────────────────────────────────────────────────
echo   Admin Login      :  admin / Admin@123
echo   CHANGE YOUR PASSWORD AFTER FIRST LOGIN!
echo  ============================================================
echo.
echo  Opening browser in 6 seconds...
timeout /t 6 /nobreak >nul
start http://localhost:%APP_PORT%
timeout /t 2 /nobreak >nul
start http://localhost:%ADMIN_PORT%
echo.
echo  Press any key to close this launcher (services keep running)...
pause >nul

