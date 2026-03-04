@echo off
echo === Starting backend on port 8002 ===
start /B python -m uvicorn backend.main:app --port 8002 --no-access-log
timeout /t 6 /nobreak >nul
echo === Running auth tests ===
python test_auth_debug_v2.py 8002
echo === Done ===
pause

