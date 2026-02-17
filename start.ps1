# Start KrishiMitra Application (PowerShell)
Write-Host "Starting KrishiMitra Backend and Frontend..." -ForegroundColor Green
Write-Host ""

# Start Backend Server
Write-Host "Starting Backend Server on http://127.0.0.1:8000" -ForegroundColor Cyan
$backend = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000" -PassThru

# Wait for backend to start
Start-Sleep -Seconds 5

# Start Streamlit Frontend
Write-Host "Starting Streamlit Frontend on http://localhost:8501" -ForegroundColor Cyan
$frontend = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; streamlit run app.py" -PassThru

Write-Host ""
Write-Host "Both servers are starting..." -ForegroundColor Green
Write-Host "Backend: http://127.0.0.1:8000" -ForegroundColor Yellow
Write-Host "Frontend: http://localhost:8501" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C in each window to stop the servers" -ForegroundColor Red

