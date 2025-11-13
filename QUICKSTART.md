# Quick Start Guide

Get the Image-to-Excel app running in 5 minutes!

## Prerequisites

- Python 3.11+ (or Docker)
- Node.js 18+ (or Docker)
- Tesseract OCR (for local setup)

## Option 1: Docker (Easiest)

```bash
# 1. Clone and enter directory
git clone https://github.com/yourusername/image-to-excel.git
cd image-to-excel

# 2. Start services
docker-compose up

# 3. Open in browser
# Frontend: http://localhost:5173
# API Docs: http://localhost:8000/docs
```

✅ Done! Drag and drop an image to get started.

## Option 2: Local Setup (Windows)

### Backend

```powershell
# 1. Navigate to backend
cd backend

# 2. Create & activate virtual environment
python -m venv venv
.\venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install Tesseract (if not already installed)
# Download: https://github.com/UB-Mannheim/tesseract/wiki
# Then set TESSERACT_PATH in .env

# 5. Configure environment
copy .env.example .env

# 6. Create required directories
mkdir logs uploads\temp uploads\output

# 7. Run server
python app.py
```

Backend now runs on: **http://localhost:8000**

### Frontend (New PowerShell/Terminal)

```powershell
# 1. Navigate to frontend
cd frontend

# 2. Install dependencies
npm install

# 3. Start development server
npm run dev
```

Frontend now runs on: **http://localhost:5173**

## Option 3: Local Setup (macOS/Linux)

### Backend

```bash
cd backend

# Create & activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install system dependencies (Ubuntu)
sudo apt-get install tesseract-ocr libtesseract-dev

# Install Python dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Create directories
mkdir -p logs uploads/temp uploads/output

# Run server
python app.py
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## Verify Installation

1. **Health Check**: http://localhost:8000/health
   - Should return `{"status": "healthy", ...}`

2. **API Documentation**: http://localhost:8000/docs
   - Interactive Swagger UI for testing endpoints

3. **Frontend**: http://localhost:5173
   - You should see the Image-to-Excel interface

## First Test

1. Open **http://localhost:5173** in your browser
2. Drag and drop a JPG, PNG, GIF, or BMP image
3. Click "Extract Text & Tables"
4. Review the extracted content
5. Click "Excel" or "Word" to download

## Troubleshooting

**Can't connect to backend?**
```bash
# Check if backend is running
curl http://localhost:8000/health

# Check if port 8000 is in use
# Windows: netstat -ano | findstr :8000
# macOS/Linux: lsof -i :8000
```

**Tesseract not found?**
```bash
# Windows: Download from
https://github.com/UB-Mannheim/tesseract/wiki

# macOS: brew install tesseract
# Ubuntu: sudo apt-get install tesseract-ocr
```

**Module not found errors?**
```bash
# Reinstall dependencies
cd backend
pip install --force-reinstall -r requirements.txt
```

**Port already in use?**
```bash
# Change port in backend/.env
PORT=8001

# Change port in frontend/vite.config.ts
port: 5174
```

## Next Steps

- 📖 Read [README.md](./README.md) for full documentation
- 🔒 Review [SECURITY.md](./SECURITY.md) for security info
- 📝 Check [DEPLOYMENT.md](./DEPLOYMENT.md) for production setup
- 🧪 Run tests: `pytest backend/tests/ -v`

## Commands Reference

| Command | Purpose |
|---------|---------|
| `docker-compose up` | Start full stack with Docker |
| `python app.py` | Start FastAPI backend |
| `npm run dev` | Start React frontend |
| `npm run build` | Build frontend for production |
| `pytest tests/ -v` | Run backend tests |
| `npm run lint` | Run ESLint on frontend |

## Performance Tips

- 🖼️ Use clear, high-contrast images for best OCR
- 📱 Resize large images before uploading
- 🗂️ Process images one at a time
- 💾 Close browser tabs to free memory

## Getting Help

- 📖 Documentation: See README.md
- 🐛 Issues: https://github.com/yourusername/image-to-excel/issues
- 💬 Discussions: https://github.com/yourusername/image-to-excel/discussions

---

**Happy extracting! 🚀**
