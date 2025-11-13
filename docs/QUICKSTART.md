# Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites

- Python 3.11+ (https://www.python.org)
- Node.js 18+ (https://nodejs.org)
- Tesseract OCR (https://github.com/UB-Mannheim/tesseract/wiki)

## 1. Install Tesseract

### Windows
1. Download installer from https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer
3. Keep default path: `C:\Program Files\Tesseract-OCR`

### macOS
```bash
brew install tesseract
```

### Linux (Ubuntu/Debian)
```bash
sudo apt-get install tesseract-ocr
```

## 2. Clone Repository
```bash
git clone https://github.com/yourusername/image-to-excel-word.git
cd image-to-excel-word
```

## 3. Setup Backend

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Start backend server
python main.py
```

Backend runs on: http://localhost:8000

## 4. Setup Frontend (in new terminal)

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend runs on: http://localhost:5173

## 5. Open in Browser

Visit: **http://localhost:5173**

## Usage

1. **Upload Image**: Drag and drop or click to select an image
2. **Extract**: Click "Extract Text & Tables" button
3. **Review**: Edit extracted text as needed
4. **Export**: Choose Excel (.xlsx) or Word (.docx) format
5. **Download**: File downloads automatically

## Example Images

Find sample images in `docs/samples/` to test:
- `invoice.jpg` - Table extraction example
- `document.png` - Text extraction example
- `receipt.pdf` - PDF processing example

## Common Issues

### Issue: Tesseract not found
**Solution**: Ensure Tesseract is installed and path is correct in `.env`

### Issue: Port 8000 or 5173 already in use
**Solution**: 
- Backend: Edit `main.py` and change port number
- Frontend: Run `npm run dev -- --port 5174`

### Issue: Dependencies won't install
**Solution**: 
```bash
pip install --upgrade pip
pip install --force-reinstall -r requirements.txt
```

### Issue: OCR returning empty text
**Solution**: 
- Use clearer images
- Try preprocessing in settings
- Check image quality

## Next Steps

- Read [README.md](../README.md) for full documentation
- Check [SECURITY.md](SECURITY.md) for security details
- Review [API.md](API.md) for API endpoints
- See [DEPLOYMENT.md](DEPLOYMENT.md) for production setup

## Docker (Optional)

To run with Docker:

```bash
docker-compose up
```

This will start both backend and frontend in containers.

## Stop the Application

Press `Ctrl+C` in each terminal to stop the servers.

## Deactivate Virtual Environment

```bash
# macOS/Linux:
deactivate

# Windows:
deactivate
```

---

**Ready to use!** 🎉

Need help? Check the full [README.md](../README.md) or create an issue on GitHub.
