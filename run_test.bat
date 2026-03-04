@echo off
cd /d C:\laragon\www\kakumbi-agri-ai
echo Running import test...
python test_admin_imports.py
echo.
echo Exit code: %ERRORLEVEL%
pause

