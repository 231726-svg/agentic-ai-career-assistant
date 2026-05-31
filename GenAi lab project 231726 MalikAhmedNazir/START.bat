@echo off
title CareerAI - Agentic AI Career Assistant
color 0A

echo.
echo  ============================================
echo    Agentic AI Career ^& Resume Assistant
echo    by Malik Ahmed Nazir - 231726
echo  ============================================
echo.

REM ── Check if .env exists ──────────────────────
if not exist ".env" (
    echo  [!] .env file not found!
    echo.
    echo  Please do this first:
    echo    1. Get your FREE Gemini API key from:
    echo       https://aistudio.google.com/app/apikey
    echo.
    echo    2. Run this command:
    echo       copy .env.example .env
    echo.
    echo    3. Open .env in Notepad and replace:
    echo       GEMINI_API_KEY=your_gemini_api_key_here
    echo       with your actual key
    echo.
    pause
    exit /b 1
)

REM ── Check if key is still placeholder ─────────
findstr /C:"your_gemini_api_key_here" .env >nul 2>&1
if %errorlevel%==0 (
    echo  [!] You have not set your Gemini API key yet!
    echo.
    echo  Open .env in Notepad and replace:
    echo    GEMINI_API_KEY=your_gemini_api_key_here
    echo  with your actual API key from:
    echo    https://aistudio.google.com/app/apikey
    echo.
    pause
    exit /b 1
)

echo  [OK] .env file found with API key
echo.

REM ── Start FastAPI backend ─────────────────────
echo  [1/2] Starting FastAPI backend on http://localhost:8000 ...
echo.
start "CareerAI Backend" cmd /k "color 0B && echo  CareerAI Backend - Running... && echo. && python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000"

REM ── Wait 3 seconds for backend to boot ────────
timeout /t 3 /nobreak >nul

REM ── Start frontend server ─────────────────────
echo  [2/2] Starting frontend on http://localhost:3000 ...
echo.
start "CareerAI Frontend" cmd /k "color 0D && echo  CareerAI Frontend - Serving on http://localhost:3000 && echo. && python -m http.server 3000 --directory frontend"

REM ── Wait 2 seconds then open browser ──────────
timeout /t 2 /nobreak >nul

echo  Opening browser...
start http://localhost:3000

echo.
echo  ============================================
echo   Both servers are running!
echo.
echo   Frontend : http://localhost:3000
echo   Backend  : http://localhost:8000
echo   API Docs : http://localhost:8000/docs
echo.
echo   To STOP: Close both server windows
echo  ============================================
echo.
pause
