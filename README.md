# Image to Excel/Word Application

Extract text and tables from images instantly with our powerful OCR application. Convert images to Excel (.xlsx) or Word (.docx) documents with high accuracy and interactive editing.

## Features

✨ **Core Features**
- 📷 Upload images (JPG, PNG, GIF, BMP) via drag-and-drop or file selection
- 🔍 Advanced OCR with Tesseract - extract text with confidence scoring
- 📊 Automatic table detection and extraction
- ✏️ Interactive text editor - review and correct OCR results
- 💾 Export to Excel (.xlsx) with formatted tables
- 📄 Export to Word (.docx) with professional formatting
- ⚡ Fast processing (typically 2-10 seconds per image)

🔒 **Security**
- File type validation with magic byte checking
- File size limits (50MB per file, 200MB total)
- Secure filename sanitization
- Rate limiting (100 requests/hour)
- CORS protection
- Temporary file cleanup

🎨 **User Experience**
- Modern, responsive gradient UI
- Real-time preview
- Progress indicators
- Confidence scores for OCR results
- Processing time display
- Error handling with helpful messages

## Quick Start

### Using Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/image-to-excel.git
cd image-to-excel

# Start with Docker Compose
docker-compose up

# Access the app
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Manual Setup

**Backend Requirements:**
- Python 3.11+
- Tesseract OCR
- OpenCV
- FastAPI

**Frontend Requirements:**
- Node.js 18+
- npm or yarn

**Backend Setup:**
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Run server
python app.py
# Server runs on http://localhost:8000
```

**Frontend Setup:**
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
# Runs on http://localhost:5173
```

## API Documentation

### Upload & Process Image
```bash
POST /api/upload
Content-Type: multipart/form-data

file: <image_file>
detect_tables: true/false
```

**Response:**
```json
{
  "text": "Extracted text content...",
  "confidence": 0.92,
  "tables": [
    {
      "id": 0,
      "data": [["Header1", "Header2"], ["Cell1", "Cell2"]],
      "bbox": {"x": 100, "y": 50, "width": 400, "height": 300},
      "confidence": 0.88
    }
  ],
  "processing_time": 3.45
}
```

### Export Document
```bash
POST /api/export
Content-Type: application/json

{
  "format": "excel",  // or "word"
  "filename": "output",
  "content": "Extracted text...",
  "tables": []
}
```

### Health Check
```bash
GET /health
```

## Configuration

Edit `backend/.env`:
```env
ENVIRONMENT=development
MAX_FILE_SIZE_MB=50
MAX_TOTAL_FILES_MB=200
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW_SECONDS=3600
TESSERACT_PATH=/usr/bin/tesseract
```

## Testing

**Backend Tests:**
```bash
cd backend
pytest tests/ -v
```

**Frontend Build Test:**
```bash
cd frontend
npm run build
npm run type-check
```

**Full Integration:**
```bash
docker-compose up
```

## Project Structure

```
image-to-excel/
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── ocr_engine.py          # OCR processing
│   ├── table_detector.py      # Table detection
│   ├── export_handler.py      # Excel/Word export
│   ├── security.py            # File validation
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile             # Backend container
│   └── .env.example           # Environment template
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx            # Main component
│   │   ├── App.css            # Styling
│   │   └── main.tsx           # Entry point
│   ├── package.json           # Dependencies
│   ├── vite.config.ts         # Vite config
│   ├── tsconfig.json          # TypeScript config
│   ├── tailwind.config.js     # Tailwind config
│   ├── Dockerfile             # Frontend container
│   └── index.html             # HTML template
│
├── tests/
│   └── test_app.py            # Backend tests
│
├── .github/
│   └── workflows/
│       └── tests.yml          # CI/CD pipeline
│
├── docker-compose.yml         # Docker Compose config
└── README.md                  # This file
```

## Performance

- **Image Processing:** 2-10 seconds depending on image size and complexity
- **OCR Confidence:** Typically 85-95% for printed text, 70-85% for handwriting
- **Table Detection:** Accurate for structured tables with clear borders
- **Export Speed:** < 1 second for conversion to Excel/Word

## Supported Formats

**Input:**
- JPEG (.jpg, .jpeg)
- PNG (.png)
- GIF (.gif)
- BMP (.bmp)

**Output:**
- Excel (.xlsx)
- Word (.docx)

## Security Considerations

✅ **Implemented:**
- File type validation with magic bytes
- File size limits
- Input sanitization
- Rate limiting
- CORS protection
- Secure temp file cleanup
- Logging and monitoring

⚠️ **Recommended for Production:**
- Use HTTPS
- Implement user authentication
- Deploy behind reverse proxy (Nginx)
- Use managed database for persistent storage
- Implement advanced DDoS protection
- Regular security audits

## Troubleshooting

**Issue:** "Tesseract not found"
- **Solution:** Install Tesseract OCR
  - Ubuntu: `sudo apt-get install tesseract-ocr`
  - macOS: `brew install tesseract`
  - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki

**Issue:** Port already in use
- **Solution:** Change port in backend `.env` or frontend `vite.config.ts`

**Issue:** CORS errors
- **Solution:** Verify `ALLOWED_ORIGINS` in backend `.env`

**Issue:** Low OCR accuracy
- **Solution:** Try preprocessing options or provide clearer images

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues, questions, or suggestions:
- Open an GitHub issue
- Check documentation in `/docs`
- Review SECURITY.md for security concerns

## Changelog

### v1.0.0 (Initial Release)
- ✅ OCR text extraction
- ✅ Table detection and export
- ✅ Excel/Word export
- ✅ Interactive UI
- ✅ Security hardening
- ✅ Docker support
- ✅ CI/CD pipeline

---

**Made with ❤️ for accurate document digitization**
