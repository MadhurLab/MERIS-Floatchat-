@echo off
title MERIS - Ocean Data Intelligence

cd /d "%~dp0"

echo.
echo ==========================================
echo              MERIS
echo       Ocean Data Intelligence
echo ==========================================
echo.

echo [1/3] Starting MERIS backend...
start "MERIS Backend" cmd /k "cd /d %~dp0 && python -m uvicorn backend.api.src.main:app --reload --port 8000"

timeout /t 3 /nobreak >nul

echo [2/3] Starting MERIS frontend...
start "MERIS Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

timeout /t 5 /nobreak >nul

echo [3/3] Opening MERIS dashboard...
start "" "http://localhost:5173"

echo.
echo MERIS is starting.
echo.
echo Backend:  http://127.0.0.1:8000
echo Frontend: http://localhost:5173
echo.
echo Keep the two MERIS terminal windows open while using the application.
echo.
pause