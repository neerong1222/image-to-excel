#!/usr/bin/env bash
# Image-to-Excel Quick Start Script (Unix/Linux/macOS)
# This script helps you get started quickly

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║       Image-to-Excel - Interactive OCR Application         ║"
echo "║                   Quick Start Script                       ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Get project directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "Project Location: $SCRIPT_DIR"
echo ""

# Check if Docker is available
if command -v docker &> /dev/null; then
    echo "✅ Docker found"
    read -p "Do you want to use Docker? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Starting with Docker Compose..."
        docker-compose up
        exit 0
    fi
fi

# Manual setup
echo "Manual Setup Chosen"
echo ""
echo "Choose which component to start:"
echo "1) Backend (FastAPI + Tesseract OCR)"
echo "2) Frontend (React + Vite)"
echo "3) Both (requires two terminals)"
echo ""
read -p "Enter choice (1-3): " choice

case $choice in
    1)
        echo "Starting Backend..."
        cd backend
        if [ ! -d "venv" ]; then
            echo "Creating virtual environment..."
            python3 -m venv venv
        fi
        echo "Activating venv..."
        source venv/bin/activate
        echo "Installing/updating dependencies..."
        pip install -r requirements.txt
        echo ""
        echo "╔════════════════════════════════════════════════════════╗"
        echo "║        Backend starting on http://localhost:8000       ║"
        echo "║      API Docs: http://localhost:8000/docs             ║"
        echo "║    Press Ctrl+C to stop                               ║"
        echo "╚════════════════════════════════════════════════════════╝"
        echo ""
        python app.py
        ;;
    2)
        echo "Starting Frontend..."
        cd frontend
        if [ ! -d "node_modules" ]; then
            echo "Installing dependencies..."
            npm install
        fi
        echo ""
        echo "╔════════════════════════════════════════════════════════╗"
        echo "║        Frontend starting on http://localhost:5173      ║"
        echo "║    Press Ctrl+C to stop                               ║"
        echo "╚════════════════════════════════════════════════════════╝"
        echo ""
        npm run dev
        ;;
    3)
        echo "Starting both services..."
        echo ""
        echo "Backend setup:"
        cd backend
        if [ ! -d "venv" ]; then
            python3 -m venv venv
        fi
        source venv/bin/activate
        pip install -r requirements.txt
        echo ""
        echo "Starting backend in background..."
        python app.py &
        BACKEND_PID=$!
        echo "Backend PID: $BACKEND_PID"
        sleep 2
        
        echo ""
        echo "Frontend setup:"
        cd ../frontend
        if [ ! -d "node_modules" ]; then
            npm install
        fi
        echo ""
        echo "Starting frontend..."
        npm run dev
        echo ""
        echo "Killing background backend process..."
        kill $BACKEND_PID 2>/dev/null
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac
