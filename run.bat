@echo off
REM Image to Excel/Word Converter - Run Script
REM Starts both backend and frontend

echo.
echo ========================================
echo Starting Image to Excel/Word App
echo ========================================
echo.

REM Get project root
set PROJECT_ROOT=%cd%

echo Starting Backend...
start cmd /k "cd %PROJECT_ROOT%\backend && venv\Scripts\activate.bat && python main.py"

timeout /t 2 /nobreak

echo Starting Frontend...
start cmd /k "cd %PROJECT_ROOT%\frontend && npm run dev"

echo.
echo ========================================
echo Application Starting!
echo ========================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo.
echo Closing this window will NOT stop the application.
echo Close the backend and frontend windows individually to stop.
echo.
pause
