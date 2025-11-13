"""
Image to Excel/Word Application
FastAPI backend for OCR, table detection, and document export
"""

import os
import logging
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from collections import defaultdict
import time

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from ocr_engine import OCREngine
from table_detector import TableDetector
from export_handler import ExportHandler
from security import FileValidator, sanitize_filename

# Load environment variables
load_dotenv()

# Configure logging
log_dir = Path(os.getenv("LOG_DIR", "./logs"))
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO")),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_dir / "app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Image to Excel/Word OCR",
    description="Extract text and tables from images, export to Excel or Word",
    version="1.0.0"
)

# CORS Configuration
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
file_validator = FileValidator()
ocr_engine = OCREngine()
table_detector = TableDetector()
export_handler = ExportHandler()

# Rate limiting storage
rate_limit_store = defaultdict(list)
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", 100))
RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", 3600))

# Create necessary directories
Path(os.getenv("UPLOAD_TEMP_DIR", "./uploads/temp")).mkdir(parents=True, exist_ok=True)
Path(os.getenv("OUTPUT_DIR", "./uploads/output")).mkdir(parents=True, exist_ok=True)


# Models
class OCRResult(BaseModel):
    """OCR result model"""
    text: str = Field(..., description="Extracted text")
    confidence: float = Field(..., description="Confidence score 0-1")
    tables: List[Dict[str, Any]] = Field(default_factory=list, description="Detected tables")
    processing_time: float = Field(..., description="Processing time in seconds")


class ExportRequest(BaseModel):
    """Export request model"""
    format: str = Field(..., description="Export format: 'excel' or 'word'")
    filename: str = Field(..., description="Output filename")
    content: str = Field(..., description="OCR'd text content")
    tables: List[Dict[str, Any]] = Field(default_factory=list, description="Tables to export")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: str
    environment: str


# Rate limiting middleware
def check_rate_limit(client_ip: str) -> bool:
    """Check if client has exceeded rate limit"""
    current_time = time.time()
    window_start = current_time - RATE_LIMIT_WINDOW
    
    # Remove old requests
    rate_limit_store[client_ip] = [
        req_time for req_time in rate_limit_store[client_ip]
        if req_time > window_start
    ]
    
    if len(rate_limit_store[client_ip]) >= RATE_LIMIT_REQUESTS:
        return False
    
    rate_limit_store[client_ip].append(current_time)
    return True


# Routes
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "environment": os.getenv("ENVIRONMENT", "production")
    }


@app.post("/api/upload", response_model=OCRResult)
async def upload_and_process(
    file: UploadFile = File(...),
    detect_tables: bool = True
):
    """
    Upload an image file and process with OCR
    
    Args:
        file: Image file (JPG, PNG, GIF, BMP)
        detect_tables: Whether to detect and extract tables
    
    Returns:
        OCRResult with extracted text and detected tables
    """
    client_ip = "127.0.0.1"  # In production, get from request
    
    # Check rate limit
    if not check_rate_limit(client_ip):
        raise HTTPException(status_code=429, detail="Rate limit exceeded: 100 requests per hour")
    
    start_time = time.time()
    
    try:
        # Validate file
        is_valid, error_message = await file_validator.validate_file(file)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_message)
        
        # Read and save temp file
        temp_dir = Path(os.getenv("UPLOAD_TEMP_DIR", "./uploads/temp"))
        safe_filename = sanitize_filename(file.filename)
        temp_path = temp_dir / f"{datetime.now().timestamp()}_{safe_filename}"
        
        contents = await file.read()
        with open(temp_path, "wb") as f:
            f.write(contents)
        
        logger.info(f"File uploaded: {safe_filename}")
        
        # Run OCR
        text, confidence = await asyncio.to_thread(
            ocr_engine.extract_text,
            str(temp_path)
        )
        
        # Detect tables if requested
        tables = []
        if detect_tables:
            tables = await asyncio.to_thread(
                table_detector.detect_and_extract,
                str(temp_path)
            )
            logger.info(f"Detected {len(tables)} tables")
        
        processing_time = time.time() - start_time
        
        # Clean up temp file after a delay
        asyncio.create_task(cleanup_temp_file(temp_path))
        
        return {
            "text": text,
            "confidence": confidence,
            "tables": tables,
            "processing_time": processing_time
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing file: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Error processing image")


@app.post("/api/export")
async def export_document(request: ExportRequest):
    """
    Export extracted content to Excel or Word format
    
    Args:
        request: ExportRequest with format, filename, content, and tables
    
    Returns:
        FileResponse with generated document
    """
    try:
        # Validate format
        if request.format.lower() not in ["excel", "word"]:
            raise HTTPException(status_code=400, detail="Format must be 'excel' or 'word'")
        
        # Sanitize filename
        safe_filename = sanitize_filename(request.filename)
        if not safe_filename:
            safe_filename = f"export_{datetime.now().timestamp()}"
        
        # Generate document
        output_dir = Path(os.getenv("OUTPUT_DIR", "./uploads/output"))
        output_path = await asyncio.to_thread(
            export_handler.export,
            request.format.lower(),
            safe_filename,
            request.content,
            request.tables,
            output_dir
        )
        
        logger.info(f"Document exported: {safe_filename} ({request.format})")
        
        # Return file
        return FileResponse(
            path=output_path,
            filename=Path(output_path).name,
            media_type="application/octet-stream"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting document: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Error exporting document")


@app.get("/api/cleanup")
async def cleanup_uploads(background_tasks: BackgroundTasks):
    """Clean up old temporary files"""
    background_tasks.add_task(cleanup_old_files)
    return {"status": "Cleanup scheduled"}


# Utility functions
async def cleanup_temp_file(file_path: Path, delay: int = 3600):
    """Clean up temporary file after delay"""
    await asyncio.sleep(delay)
    try:
        if file_path.exists():
            file_path.unlink()
            logger.info(f"Cleaned up temp file: {file_path.name}")
    except Exception as e:
        logger.warning(f"Error cleaning up file {file_path}: {str(e)}")


def cleanup_old_files(max_age_seconds: int = 86400):
    """Clean up files older than max_age_seconds"""
    temp_dir = Path(os.getenv("UPLOAD_TEMP_DIR", "./uploads/temp"))
    output_dir = Path(os.getenv("OUTPUT_DIR", "./uploads/output"))
    
    current_time = time.time()
    
    for directory in [temp_dir, output_dir]:
        if not directory.exists():
            continue
        
        for file in directory.iterdir():
            if file.is_file():
                file_age = current_time - file.stat().st_mtime
                if file_age > max_age_seconds:
                    try:
                        file.unlink()
                        logger.info(f"Cleaned up old file: {file.name}")
                    except Exception as e:
                        logger.warning(f"Error cleaning up file {file.name}: {str(e)}")


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    logger.error(f"HTTP Exception: {exc.detail}")
    return {"error": exc.detail}


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return {"error": "Internal server error"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level=os.getenv("LOG_LEVEL", "info").lower()
    )
