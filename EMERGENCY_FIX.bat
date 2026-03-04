@echo off
chcp 65001 >nul 2>&1
color 0C
title Kakumbi Agri AI - Emergency Fix
cd /d C:\laragon\www\kakumbi-agri-ai
set PYTHONUTF8=1
set PYTHONWARNINGS=ignore
cls
echo.
echo  ============================================================
echo   K A K U M B I   A G R I   A I
echo   EMERGENCY FIX  ^|  Unlock + Repair
echo  ============================================================
echo.
echo  This will:
echo    - Pin bcrypt==4.2.1 (compatible with passlib)
echo    - Pin passlib==1.7.4
echo    - Repair any corrupt JSON files
echo    - FORCE UNLOCK the admin account (clears all locks)
echo    - Reset failed login counter to 0
echo    - Verify and repair admin password hash
echo    - Re-create database if missing
echo.
echo  Press any key to continue, or Ctrl+C to cancel...
pause >nul
echo.
python -W ignore fix_environment.py --force-unlock
echo.
if %ERRORLEVEL% EQU 0 (
    color 0A
    echo  ============================================================
    echo   FIX COMPLETE - System is ready to start.
    echo   Admin login: admin / Admin@123
    echo   Now run: START_SYSTEM.bat or START_ADMIN.bat
    echo  ============================================================
) else (
    color 0C
    echo  ============================================================
    echo   FIX HAD ERRORS - Check output above carefully.
    echo   Try: python -m pip install bcrypt==4.2.1 passlib==1.7.4 --force-reinstall
    echo  ============================================================
)
echo.
pause
