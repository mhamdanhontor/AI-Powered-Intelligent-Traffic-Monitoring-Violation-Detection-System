@echo off
title SafeTraffic AI System Launcher
color 0b

echo ==========================================================
echo    SAFE-TRAFFIC AI: INTELLIGENT ENFORCEMENT SYSTEM v2.0
echo ==========================================================
echo.
echo Starting FastAPI Backend Server (Port 8000)...
start "SafeTraffic AI - Backend (FastAPI)" cmd /k "cd /d "%~dp0backend" && "..\venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

echo Starting React + Vite Frontend Server (Port 5173)...
start "SafeTraffic AI - Frontend (Vite)" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo Waiting for servers to initialize...
timeout /t 3 /nobreak > nul

echo Launching Command Center in your browser...
start http://localhost:5173

echo.
echo ==========================================================
echo System is running!
echo - Web Dashboard: http://localhost:5173
echo - Backend API:   http://127.0.0.1:8000/docs
echo.
echo (Keep the two backend/frontend console windows open while using the app)
echo ==========================================================
pause

