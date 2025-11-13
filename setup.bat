@echo off
REM Image-to-Excel Setup Script

echo.
echo ========================================
echo Image-to-Excel Setup
echo ========================================
echo.

cd backend

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.11+
    exit /b 1
)

echo [1/5] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo Error creating venv
    exit /b 1
)

echo [2/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Error activating venv
    exit /b 1
)

echo [3/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error installing dependencies
    exit /b 1
)

echo [4/5] Creating directories...
mkdir logs 2>nul
mkdir uploads\temp 2>nul
mkdir uploads\output 2>nul

echo [5/5] Creating environment file...
if not exist .env (
    copy .env.example .env
    echo Created .env file. Please configure if needed.
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the backend:
echo   cd backend
echo   .\venv\Scripts\activate.bat
echo   python app.py
echo.
echo Then in another terminal, to start frontend:
echo   cd frontend
echo   npm install
echo   npm run dev
echo.
echo Backend will run on: http://localhost:8000
echo Frontend will run on: http://localhost:5173
echo.
pause
