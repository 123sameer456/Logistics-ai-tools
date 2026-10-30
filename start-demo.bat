@echo off
title Sams Logistic AI Tool Hub
echo Starting Sams Logistic AI Tool Hub...
cd /d "%~dp0"
start "Backend (FastAPI :8000)" cmd /k "python -m uvicorn backend.main:app --port 8000"
cd frontend
start "Frontend (Vite :5173)" cmd /k "npm.cmd run dev"
timeout /t 6 >nul
start http://localhost:5173
echo.
echo Backend:  http://localhost:8000  (API docs at /docs)
echo Frontend: http://localhost:5173
echo Close the two windows to stop the demo.
