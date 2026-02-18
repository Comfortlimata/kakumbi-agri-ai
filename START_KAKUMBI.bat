@echo off
REM Kakumbi Agri AI - Quick Start Script for Windows
REM This script starts both backend and frontend servers

echo.
echo ========================================
echo   Kakumbi Agri AI - Starting System
echo   Zambian Agriculture Assistant
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://www.python.org
    pause
    exit /b 1
)

echo [1/4] Checking Python installation...
python --version

echo.
echo [2/4] Installing/Updating dependencies...
pip install -r requirements.txt --quiet

echo.
echo [3/4] Testing system configuration...
REM Enable UTF-8 encoding for proper Unicode character display
chcp 65001 >nul
python test_kakumbi_system.py
chcp 1252 >nul

echo.
echo ========================================
echo   Starting Servers
echo ========================================
echo.
echo Backend API will run on: http://localhost:8000
echo Frontend UI will run on: http://localhost:8501
echo.
echo Press Ctrl+C in each window to stop servers
echo.

REM Start backend in new window
echo [4/4] Starting backend server...
start "Kakumbi Backend API" cmd /k "python -m uvicorn backend.main:app --reload"

REM Wait a bit for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend in new window
echo [4/4] Starting frontend UI...
start "Kakumbi Frontend UI" cmd /k "streamlit run app.py"

echo.
echo ========================================
echo   Servers Started!
echo ========================================
echo.
echo Your browser should open automatically.
echo If not, open: http://localhost:8501
echo.
echo Close the terminal windows to stop servers.
echo.

timeout /t 5 /nobreak
exit

