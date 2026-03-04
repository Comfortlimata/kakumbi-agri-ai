@echo off
chcp 65001 >nul 2>&1
color 0A
title Kakumbi Agri AI - Admin Portal
cd /d C:\laragon\www\kakumbi-agri-ai
set GUEST_FREE_PROMPTS=2
set SLIDE_DURATION_MS=4000
set API_PORT=8000
set ADMIN_PORT=8503
set APP_PORT=8502
set API_WAIT_SECS=5
set BROWSER_WAIT_SECS=6
set PROJECT_DIR=C:\laragon\www\kakumbi-agri-ai
set PYTHONWARNINGS=ignore
cls
echo.
echo  ============================================================
echo   K A K U M B I   A G R I   A I
echo   ADMIN DASHBOARD  ^|  Secure Portal v2.3
echo  ============================================================
echo.
echo  Guest Free Prompts     : %GUEST_FREE_PROMPTS% per session
echo  Carousel Slide Speed   : every %SLIDE_DURATION_MS% ms
echo  Backend API Port       : %API_PORT%
echo  Admin Dashboard Port   : %ADMIN_PORT%
echo.

rem ---- Detect Python executable: prefer 'python', fall back to 'py -3'
where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set PY=python
) else (
    where py >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        set PY=py -3
    ) else (
        echo  [ERROR] Python not found in PATH! Install Python 3.9+ and try again.
        pause
        exit /b 1
    )
)

echo  [Using Python command:] %PY%

echo  [1/5]  Checking Python version...
%PY% --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo  [ERROR] Python command '%PY%' failed. Please ensure Python is installed and accessible.
    pause
    exit /b 1
)
%PY% --version
echo  [OK] Python found.
echo.

echo  [2/5]  Running self-healing environment fix...
echo         (pins bcrypt==4.2.1, repairs JSON, FORCE UNLOCKS accounts, verifies DB)
%PY% -W ignore fix_environment.py --force-unlock
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo  [ERROR] Environment fix failed! Run EMERGENCY_FIX.bat
    pause
    exit /b 1
)
echo.

echo  [2b/5] Running DB schema migration (adds new security columns if missing)...
%PY% -W ignore backend/scripts/alter_tables.py
echo  [2c/5] Migrating any JSON users to DB...
%PY% -W ignore backend/scripts/migrate_users_to_db.py
echo.

echo  [3/5]  Applying runtime configuration...
%PY% -W ignore backend/scripts/apply_runtime_config.py %GUEST_FREE_PROMPTS% %SLIDE_DURATION_MS%
echo  [OK] Guest prompt limit = %GUEST_FREE_PROMPTS%
echo  [OK] Carousel speed = %SLIDE_DURATION_MS%ms
echo.

echo  [4/5]  Starting Backend API on port %API_PORT%...
start "Kakumbi API" cmd /k "chcp 65001 && cd /d %PROJECT_DIR% && set PYTHONWARNINGS=ignore && %PY% -W ignore -m uvicorn backend.main:app --port %API_PORT% --log-level warning"
echo  [OK] API starting - waiting %API_WAIT_SECS%s...
powershell -Command "Start-Sleep -Seconds %API_WAIT_SECS%"
echo.

echo  [5/5]  Starting Admin Dashboard on port %ADMIN_PORT%...
start "Kakumbi Admin" cmd /k "chcp 65001 && cd /d %PROJECT_DIR% && set PYTHONWARNINGS=ignore && %PY% -W ignore -m streamlit run admin_app.py --server.port %ADMIN_PORT% --server.headless true"
echo  [OK] Admin Dashboard starting.
echo.
echo  ============================================================
echo   ALL SERVICES LAUNCHED SUCCESSFULLY
echo   Backend API      :  http://localhost:%API_PORT%
echo   Admin Dashboard  :  http://localhost:%ADMIN_PORT%
echo   API Docs         :  http://localhost:%API_PORT%/docs
echo   ------------------------------------------------------------
echo   Admin Login      :  admin / Admin@123
echo   CHANGE YOUR PASSWORD ON FIRST LOGIN!
echo  ============================================================
echo.
echo  Opening browser in %BROWSER_WAIT_SECS% seconds...
powershell -Command "Start-Sleep -Seconds %BROWSER_WAIT_SECS%"
start "" "http://localhost:%ADMIN_PORT%"
exit /b 0

