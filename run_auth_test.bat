@echo off
echo ============================================================
echo  KAKUMBI AGRI AI - Auth Fix Test
echo ============================================================

REM Try port 8000 first, then 8001
set PORT=8000
python -c "import requests; requests.get('http://127.0.0.1:8000/', timeout=2)" 2>nul && set PORT=8000 || set PORT=8001

echo Testing on port %PORT%...
python test_auth_debug_v2.py %PORT%
pause

