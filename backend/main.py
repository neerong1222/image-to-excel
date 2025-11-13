"""
Image to Excel/Word Converter - FastAPI Backend
Extracts text, tables, and structured data from images using OCR and computer vision.
"""

import os
import uuid
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
from collections import defaultdict

import cv2
import numpy as np
import pytesseract
import pandas as pd
from PIL import Image
from io import BytesIO

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

from dotenv import load_dotenv

load_dotenv()

# Configuration
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 50 * 1024 * 1024))  # 50MB
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "bmp", "pdf"}
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "./uploads"))
TEMP_DIR = Path(os.getenv("TEMP_DIR", "./temp"))
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", 100))
RATE_LIMIT_PERIOD = int(os.getenv("RATE_LIMIT_PERIOD", 3600))  # seconds

# Create directories
UPLOAD_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(title="Image to Excel/Word Converter", version="1.0.0")

# Rate limiting storage
request_counts = defaultdict(list)


# ==================== Models ====================

class OCRResult(BaseModel):
    text: str
    tables: list
    confidence: float
    image_dimensions: dict
    processing_time: float


class ExportRequest(BaseModel):
    format: str  # "excel" or "word"
    data: dict
    filename: Optional[str] = "output"


# ==================== Middleware ====================

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Rate Limiting ====================

def check_rate_limit(client_ip: str) -> bool:
    """Check if client has exceeded rate limit."""
    now = datetime.now()
    cutoff = now - timedelta(seconds=RATE_LIMIT_PERIOD)
    
    # Clean old entries
    request_counts[client_ip] = [
        req_time for req_time in request_counts[client_ip]
        if req_time > cutoff
    ]
    
    if len(request_counts[client_ip]) >= RATE_LIMIT_REQUESTS:
        return False
    
    request_counts[client_ip].append(now)
    return True


# ==================== File Validation ====================

def is_allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def validate_image(file_path: Path) -> bool:
    """Validate that file is a valid image."""
    try:
        img = Image.open(file_path)
        img.verify()
        return True
    except Exception as e:
        logger.error(f"Image validation failed: {e}")
        return False


# ==================== Image Processing ====================

def preprocess_image(image_path: Path) -> np.ndarray:
    """Preprocess image for better OCR results."""
    img = cv2.imread(str(image_path))
    
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Apply thresholding
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    
    # Denoise
    denoised = cv2.fastNlMeansDenoising(thresh)
    
    # Upscale for better OCR
    scale = 2
    upscaled = cv2.resize(denoised, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    
    return upscaled


def detect_tables(image_path: Path) -> list:
    """Detect table regions in image using contour detection."""
    img = cv2.imread(str(image_path))
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Detect lines
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    
    # Find contours
    contours, _ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    
    table_regions = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        # Filter by size (potential table)
        if w > 50 and h > 50:
            table_regions.append({"x": x, "y": y, "width": w, "height": h})
    
    return table_regions


def extract_table_data(image_path: Path, table_region: dict) -> list:
    """Extract table data from a specific region using OCR."""
    img = cv2.imread(str(image_path))
    x, y, w, h = table_region["x"], table_region["y"], table_region["width"], table_region["height"]
    
    # Crop region
    cropped = img[y:y+h, x:x+w]
    
    # Preprocess
    gray = cv2.cvtColor(cropped, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    
    # Run OCR
    text = pytesseract.image_to_string(thresh, config='--psm 6')
    
    # Parse into rows
    rows = [line.split() for line in text.strip().split('\n') if line.strip()]
    
    return rows


def run_ocr(image_path: Path) -> tuple:
    """Run OCR on image and extract text."""
    processed = preprocess_image(image_path)
    text = pytesseract.image_to_string(processed)
    
    return text, processed


# ==================== API Endpoints ====================

@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "message": "Image to Excel/Word Converter API",
        "version": "1.0.0"
    }


@app.post("/api/upload")
async def upload_image(file: UploadFile = File(...), client_ip: str = "127.0.0.1"):
    """Upload and process image."""
    try:
        # Rate limiting
        if not check_rate_limit(client_ip):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        # Validate filename
        if not is_allowed_file(file.filename):
            raise HTTPException(status_code=400, detail="Invalid file type")
        
        # Check file size
        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail="File too large")
        
        # Save file
        file_id = str(uuid.uuid4())
        file_path = UPLOAD_DIR / f"{file_id}_{file.filename}"
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Validate image
        if not validate_image(file_path):
            file_path.unlink()
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Process image
        import time
        start_time = time.time()
        
        text, processed_img = run_ocr(file_path)
        tables = detect_tables(file_path)
        
        processing_time = time.time() - start_time
        
        # Get image dimensions
        img = Image.open(file_path)
        dimensions = {"width": img.width, "height": img.height}
        
        logger.info(f"Image processed successfully: {file_id}")
        
        return {
            "file_id": file_id,
            "text": text,
            "tables": tables,
            "image_dimensions": dimensions,
            "processing_time": round(processing_time, 2),
            "confidence": 0.85  # Placeholder
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail="Processing error")


@app.post("/api/extract-table")
async def extract_table(file_id: str, table_index: int):
    """Extract specific table data."""
    try:
        file_path = next(UPLOAD_DIR.glob(f"{file_id}_*"), None)
        if not file_path:
            raise HTTPException(status_code=404, detail="File not found")
        
        tables = detect_tables(file_path)
        if table_index >= len(tables):
            raise HTTPException(status_code=400, detail="Invalid table index")
        
        table_data = extract_table_data(file_path, tables[table_index])
        
        logger.info(f"Table extracted: {file_id}, index: {table_index}")
        
        return {
            "table_data": table_data,
            "rows": len(table_data),
            "columns": max(len(row) for row in table_data) if table_data else 0
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Table extraction error: {e}")
        raise HTTPException(status_code=500, detail="Extraction error")


@app.post("/api/export")
async def export_data(request: ExportRequest, background_tasks: BackgroundTasks):
    """Export extracted data to Excel or Word."""
    try:
        filename = request.filename or "output"
        output_format = request.format.lower()
        
        if output_format not in ["excel", "word"]:
            raise HTTPException(status_code=400, detail="Invalid format")
        
        if output_format == "excel":
            file_path = await export_to_excel(request.data, filename)
        else:
            file_path = await export_to_word(request.data, filename)
        
        # Schedule cleanup
        background_tasks.add_task(cleanup_file, file_path)
        
        logger.info(f"Data exported to {output_format}: {filename}")
        
        return FileResponse(
            path=file_path,
            filename=file_path.name,
            media_type="application/octet-stream"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Export error: {e}")
        raise HTTPException(status_code=500, detail="Export error")


# ==================== Export Functions ====================

async def export_to_excel(data: dict, filename: str) -> Path:
    """Export data to Excel file."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Extracted Data"
    
    # Header style
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Add text
    if "text" in data:
        ws["A1"] = "Extracted Text"
        ws["A1"].font = header_font
        ws["A1"].fill = header_fill
        
        text_lines = data["text"].split("\n")
        for idx, line in enumerate(text_lines, start=2):
            ws[f"A{idx}"] = line
    
    # Add tables
    if "tables" in data and data["tables"]:
        table_row = len(text_lines) + 3 if "text" in data else 2
        
        ws[f"A{table_row}"] = "Table Data"
        ws[f"A{table_row}"].font = header_font
        ws[f"A{table_row}"].fill = header_fill
        
        for table_idx, table in enumerate(data["tables"]):
            for row_idx, row in enumerate(table, start=table_row+1):
                for col_idx, cell in enumerate(row, start=1):
                    cell_obj = ws.cell(row=row_idx, column=col_idx)
                    cell_obj.value = cell
                    cell_obj.border = border
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        for cell in column:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[cell.column_letter].width = min(max_length + 2, 50)
    
    # Save file
    output_path = TEMP_DIR / f"{filename}_{datetime.now().timestamp()}.xlsx"
    wb.save(output_path)
    
    return output_path


async def export_to_word(data: dict, filename: str) -> Path:
    """Export data to Word document."""
    doc = Document()
    doc.add_heading("Extracted Data", level=0)
    
    # Add text
    if "text" in data:
        doc.add_heading("Text Content", level=1)
        doc.add_paragraph(data["text"])
    
    # Add tables
    if "tables" in data and data["tables"]:
        doc.add_heading("Table Data", level=1)
        
        for table_idx, table in enumerate(data["tables"]):
            if table:
                doc_table = doc.add_table(rows=len(table), cols=len(table[0]))
                doc_table.style = 'Light Grid Accent 1'
                
                for row_idx, row in enumerate(table):
                    for col_idx, cell_value in enumerate(row):
                        doc_table.rows[row_idx].cells[col_idx].text = str(cell_value)
                
                doc.add_paragraph()  # Spacing
    
    # Save file
    output_path = TEMP_DIR / f"{filename}_{datetime.now().timestamp()}.docx"
    doc.save(output_path)
    
    return output_path


def cleanup_file(file_path: Path):
    """Clean up temporary file after 5 minutes."""
    import time
    time.sleep(300)  # 5 minutes
    try:
        if file_path.exists():
            file_path.unlink()
            logger.info(f"Cleaned up: {file_path}")
    except Exception as e:
        logger.error(f"Cleanup error: {e}")


# ==================== Error Handlers ====================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
