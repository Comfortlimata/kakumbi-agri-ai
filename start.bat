@echo off
REM Start KrishiMitra Application
echo Starting KrishiMitra Backend and Frontend...
echo.

REM Start Backend Server
echo Starting Backend Server on http://127.0.0.1:8000
start cmd /k "cd /d %~dp0 && python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"

REM Wait a few seconds for backend to start
timeout /t 5 /nobreak

REM Start Streamlit Frontend
echo Starting Streamlit Frontend on http://localhost:8501
start cmd /k "cd /d %~dp0 && streamlit run app.py"

echo.
echo Both servers are starting...
echo Backend: http://127.0.0.1:8000
echo Frontend: http://localhost:8501
echo.
pause

