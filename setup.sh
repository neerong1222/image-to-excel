#!/bin/bash

# Image-to-Excel Setup Script

echo ""
echo "========================================"
echo "Image-to-Excel Setup"
echo "========================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 not found. Please install Python 3.11+"
    exit 1
fi

cd backend

echo "[1/6] Checking Python version..."
python3 --version

echo "[2/6] Creating virtual environment..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "Error creating venv"
    exit 1
fi

echo "[3/6] Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "Error activating venv"
    exit 1
fi

echo "[4/6] Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "Error installing dependencies"
    exit 1
fi

echo "[5/6] Creating directories..."
mkdir -p logs uploads/temp uploads/output

echo "[6/6] Creating environment file..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file. Please configure if needed."
fi

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "To start the backend:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python app.py"
echo ""
echo "Then in another terminal, to start frontend:"
echo "  cd frontend"
echo "  npm install"
echo "  npm run dev"
echo ""
echo "Backend will run on: http://localhost:8000"
echo "Frontend will run on: http://localhost:5173"
echo ""
