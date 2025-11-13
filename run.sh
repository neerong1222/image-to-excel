#!/bin/bash
# Image to Excel/Word Converter - Run Script
# Starts both backend and frontend

echo ""
echo "========================================"
echo "Starting Image to Excel/Word App"
echo "========================================"
echo ""

PROJECT_ROOT=$(pwd)

echo "Starting Backend..."
cd "$PROJECT_ROOT/backend"
source venv/bin/activate
python main.py &
BACKEND_PID=$!

sleep 2

echo "Starting Frontend..."
cd "$PROJECT_ROOT/frontend"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "========================================"
echo "Application Starting!"
echo "========================================"
echo ""
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:5173"
echo ""
echo "Press Ctrl+C to stop both services"
echo ""

# Wait for processes
wait $BACKEND_PID $FRONTEND_PID
