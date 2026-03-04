@echo off
chcp 65001 >nul 2>&1
color 0A
title AgriTech Intelligence v2.0 - Launcher
cd /d C:\laragon\www\kakumbi-agri-ai
set SLIDE_DURATION_SECS=4
set API_PORT=8000
set APP_PORT=8502
set API_WAIT_SECS=5
set BROWSER_WAIT_SECS=6
set PROJECT_DIR=C:\laragon\www\kakumbi-agri-ai
set PYTHONWARNINGS=ignore
cls
echo.
echo  ============================================================
echo   A G R I T E C H   I N T E L L I G E N C E
echo   v2.0  ^| Smart Farming Platform
echo  ============================================================
echo.
echo  Carousel slide duration : %SLIDE_DURATION_SECS% seconds
echo  Backend API port        : %API_PORT%
echo  Frontend App port       : %APP_PORT%
echo.
echo  [1/3]  Running self-healing environment fix...
echo         (fixes bcrypt, database, JSON files, unlocks accounts)
python -W ignore fix_environment.py --force-unlock
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo  [ERROR] Environment fix failed! Run EMERGENCY_FIX.bat
    pause
    exit /b 1
)
echo.
echo  [2/3]  Applying carousel slide duration...
set /a SLIDE_DURATION_MS=%SLIDE_DURATION_SECS%*1000
if exist "backend\data\carousel_slides.json" (
    python -W ignore -c "import json; p='backend/data/carousel_slides.json'; f=open(p,'r',encoding='utf-8'); d=json.load(f); f.close(); d['slide_duration_ms']=%SLIDE_DURATION_MS%; json.dump(d,open(p,'w',encoding='utf-8'),indent=2,ensure_ascii=False)"
    echo  [OK] Slide duration set to %SLIDE_DURATION_SECS%s.
) else (
    echo  [SKIP] carousel_slides.json not found.
)
echo.
echo  [3/3]  Launching Backend API on port %API_PORT%...
start "AgriTech API" cmd /k "chcp 65001 && cd /d %PROJECT_DIR% && set PYTHONWARNINGS=ignore && python -W ignore -m uvicorn backend.main:app --port %API_PORT% --log-level warning"
echo  [OK] API started - waiting %API_WAIT_SECS%s...
powershell -Command "Start-Sleep -Seconds %API_WAIT_SECS%"
echo.
echo  [4/4]  Launching Frontend App on port %APP_PORT%...
start "AgriTech UI" cmd /k "chcp 65001 && cd /d %PROJECT_DIR% && set PYTHONWARNINGS=ignore && python -W ignore -m streamlit run app_transformed.py --server.port %APP_PORT% --server.headless true"
echo  [OK] Frontend started.
echo.
echo  ============================================================
echo   ALL SERVICES LAUNCHED SUCCESSFULLY
echo   Backend API   :  http://localhost:%API_PORT%
echo   Frontend App  :  http://localhost:%APP_PORT%
echo   API Docs      :  http://localhost:%API_PORT%/docs
echo  ============================================================
echo.
echo  Opening browser in %BROWSER_WAIT_SECS% seconds...
powershell -Command "Start-Sleep -Seconds %BROWSER_WAIT_SECS%"
start "" "http://localhost:%APP_PORT%"
exit /b 0
