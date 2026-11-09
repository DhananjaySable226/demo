@echo off
title Gold Sniper Pro - XAUUSD Guardian
cd /d "%~dp0"
echo ========================================================
echo    GOLD SNIPER PRO - XAUUSD PINPOINT STRATEGY
echo    Safe Trading & Risk Guardian Tool for XM360
echo ========================================================
echo.
echo Opening Gold Sniper Pro Dashboard in your browser...
start http://127.0.0.1:8000
python -m uvicorn app:app --host 127.0.0.1 --port 8000
pause
