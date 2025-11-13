@echo off
REM Image-to-Excel Quick Start Script (Windows)
REM This script helps you get started quickly

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║       Image-to-Excel - Interactive OCR Application         ║
echo ║                   Quick Start Script                       ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

setlocal enabledelayedexpansion

REM Get project directory
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

echo Project Location: %SCRIPT_DIR%
echo.

REM Check if Docker is available
docker --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Docker found
    set /p use_docker="Do you want to use Docker? (y/n): "
    if /i "!use_docker!"=="y" (
        echo Starting with Docker Compose...
        docker-compose up
        exit /b 0
    )
)

REM Manual setup
echo Manual Setup Chosen
echo.
echo Choose which component to start:
echo 1) Backend (FastAPI + Tesseract OCR)
echo 2) Frontend (React + Vite)
echo 3) Instructions for both (requires two terminals)
echo.
set /p choice="Enter choice (1-3): "

if "%choice%"=="1" (
    echo Starting Backend...
    cd backend
    if not exist "venv" (
        echo Creating virtual environment...
        python -m venv venv
    )
    echo Activating venv...
    call venv\Scripts\activate.bat
    echo Installing/updating dependencies...
    pip install -r requirements.txt
    echo.
    echo ╔════════════════════════════════════════════════════════╗
    echo ║        Backend starting on http://localhost:8000       ║
    echo ║      API Docs: http://localhost:8000/docs             ║
    echo ║    Press Ctrl+C to stop                               ║
    echo ╚════════════════════════════════════════════════════════╝
    echo.
    python app.py
) else if "%choice%"=="2" (
    echo Starting Frontend...
    cd frontend
    if not exist "node_modules" (
        echo Installing dependencies...
        call npm install
    )
    echo.
    echo ╔════════════════════════════════════════════════════════╗
    echo ║        Frontend starting on http://localhost:5173      ║
    echo ║    Press Ctrl+C to stop                               ║
    echo ╚════════════════════════════════════════════════════════╝
    echo.
    call npm run dev
) else if "%choice%"=="3" (
    echo.
    echo To run both services:
    echo.
    echo Terminal 1 (Backend):
    echo   cd backend
    echo   .\venv\Scripts\activate.bat
    echo   python app.py
    echo.
    echo Terminal 2 (Frontend):
    echo   cd frontend
    echo   npm install
    echo   npm run dev
    echo.
    echo Then visit: http://localhost:5173
    echo.
    pause
) else (
    echo Invalid choice
    exit /b 1
)
