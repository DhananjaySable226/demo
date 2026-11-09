@echo off
title XAUUSD PINPOINT SNIPER SCANNER
color 0A
cd /d "%~dp0"
echo =======================================================
echo          XAUUSD PINPOINT SNIPER SCANNER
echo          (Strict High-Probability Signals)
echo =======================================================
echo.
python sniper_signal.py
pause
