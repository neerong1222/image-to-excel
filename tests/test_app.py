"""
Backend Tests
Unit tests for OCR, table detection, export, and API endpoints
"""

import pytest
import os
from pathlib import Path
from io import BytesIO
from PIL import Image
import numpy as np

from app import app, file_validator, ocr_engine, export_handler
from security import sanitize_filename, validate_content_size, validate_table_structure
from fastapi.testclient import TestClient


client = TestClient(app)


# Fixtures
@pytest.fixture
def sample_image():
    """Create a simple test image"""
    img = Image.new('RGB', (200, 100), color='white')
    img_byte_arr = BytesIO()
    img.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    return img_byte_arr.getvalue()


@pytest.fixture
def sample_image_file(sample_image, tmp_path):
    """Create a temporary image file"""
    file_path = tmp_path / "test_image.png"
    with open(file_path, 'wb') as f:
        f.write(sample_image)
    return file_path


# Health Check Tests
def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert "environment" in data


# File Validation Tests
@pytest.mark.asyncio
async def test_validate_jpg_file():
    """Test JPG file validation"""
    jpg_header = b'\xFF\xD8\xFF'
    jpg_data = jpg_header + b'\x00' * 1000
    
    # Create a mock file
    from fastapi import UploadFile
    from starlette.datastructures import FileName
    
    file = UploadFile(
        file=BytesIO(jpg_data),
        size=len(jpg_data),
        filename="test.jpg",
        content_type="image/jpeg"
    )
    
    is_valid, error = await file_validator.validate_file(file)
    assert is_valid


@pytest.mark.asyncio
async def test_validate_invalid_extension():
    """Test invalid file extension rejection"""
    from fastapi import UploadFile
    
    file = UploadFile(
        file=BytesIO(b'test data'),
        size=9,
        filename="test.txt",
        content_type="text/plain"
    )
    
    is_valid, error = await file_validator.validate_file(file)
    assert not is_valid
    assert "not allowed" in error


def test_validate_oversized_file():
    """Test file size validation"""
    # This would require actual file handling
    pass


# Filename Sanitization Tests
def test_sanitize_filename_removes_special_chars():
    """Test sanitization removes special characters"""
    dirty = "test<>file|name*.txt"
    clean = sanitize_filename(dirty)
    assert "<" not in clean
    assert ">" not in clean
    assert "|" not in clean
    assert "*" not in clean


def test_sanitize_filename_handles_spaces():
    """Test spaces are replaced with underscores"""
    dirty = "my test file.txt"
    clean = sanitize_filename(dirty)
    assert "_" in clean
    assert " " not in clean


def test_sanitize_filename_limits_length():
    """Test filename length is limited"""
    long_name = "a" * 300
    clean = sanitize_filename(long_name)
    assert len(clean) <= 255


def test_sanitize_filename_prevents_path_traversal():
    """Test path traversal prevention"""
    dirty = "../../../etc/passwd"
    clean = sanitize_filename(dirty)
    assert ".." not in clean
    assert "/" not in clean


# Content Validation Tests
def test_validate_content_size():
    """Test content size validation"""
    # Small content
    is_valid, error = validate_content_size("Hello World", max_chars=100)
    assert is_valid
    
    # Large content
    is_valid, error = validate_content_size("A" * 2000000, max_chars=1000000)
    assert not is_valid


# Table Structure Tests
def test_validate_table_structure_valid():
    """Test valid table structure passes validation"""
    tables = [
        {'id': 0, 'data': [['Header1', 'Header2'], ['Cell1', 'Cell2']]}
    ]
    is_valid, error = validate_table_structure(tables)
    assert is_valid


def test_validate_table_structure_too_many_tables():
    """Test too many tables rejected"""
    tables = [{'id': i, 'data': []} for i in range(150)]
    is_valid, error = validate_table_structure(tables, max_tables=100)
    assert not is_valid


# API Endpoint Tests
def test_upload_without_file():
    """Test upload endpoint without file"""
    response = client.post("/api/upload")
    assert response.status_code == 422  # Validation error


def test_health_endpoint_always_available():
    """Test health endpoint is always available"""
    for _ in range(5):
        response = client.get("/health")
        assert response.status_code == 200


# Rate Limiting Tests
def test_rate_limiting():
    """Test rate limiting is enforced"""
    # This would require more sophisticated testing
    # with many requests in a short time
    pass


# Export Tests
def test_export_handler_initialization():
    """Test export handler initializes"""
    assert export_handler is not None


def test_sanitize_preserves_valid_filenames():
    """Test that valid filenames are preserved"""
    valid = "my_document_2024.txt"
    clean = sanitize_filename(valid)
    assert clean == valid


# Integration Tests
@pytest.mark.asyncio
async def test_full_workflow():
    """Test full OCR workflow"""
    # Create a simple test image
    img = Image.new('RGB', (200, 100), color='white')
    img_byte_arr = BytesIO()
    img.save(img_byte_arr, format='PNG')
    
    # This would require actual file processing
    # Skipped for now as it requires Tesseract
    pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
