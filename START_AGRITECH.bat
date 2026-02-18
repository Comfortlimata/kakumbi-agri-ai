@echo off
REM AgriTech Intelligence - Quick Start
echo.
echo ================================================
echo   AgriTech Intelligence v2.0
echo   Transformed Appearance - Same Functions
echo ================================================
echo.
chcp 65001 >nul 2>&1
echo [1/3] Starting Backend API...
start "API" cmd /k "cd /d C:\laragon\www\kakumbi-agri-ai && python -m uvicorn backend.main:app --reload"
timeout /t 3 /nobreak >nul
echo [2/3] Starting Frontend UI...
start "UI" cmd /k "cd /d C:\laragon\www\kakumbi-agri-ai && streamlit run app_transformed.py --server.port 8502"
echo.
echo [3/3] Done! Open http://localhost:8502
echo.
timeout /t 5
exit
