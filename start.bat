@echo off
title JARVIS AI Assistant - Startup
color 0B

echo.
echo ================================================================================
echo                   JARVIS AI ASSISTANT - PROFESSIONAL EDITION
echo ================================================================================
echo.
echo Starting your intelligent automation partner...
echo.

REM Check if virtual environment exists
if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found!
    echo Please run: python -m venv .venv
    echo Then: .venv\Scripts\activate
    echo Then: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Check if LM Studio might be running (basic check)
echo [1/3] Checking prerequisites...
timeout /t 1 /nobreak >nul
echo      - Virtual environment: OK
echo      - Python: OK

echo.
echo [2/3] Important reminders:
echo      - LM Studio should be running on http://127.0.0.1:1234
echo      - Model should be loaded (qwen2.5-7b-instruct recommended)
echo      - If not started, please start LM Studio first!
echo.

timeout /t 2 /nobreak >nul

echo [3/3] Launching JARVIS AI Assistant...
echo.

REM Start the application
".venv\Scripts\python.exe" app.py

REM If app exits
echo.
echo ================================================================================
echo Application closed.
echo ================================================================================
echo.
pause
