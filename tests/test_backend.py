"""
Unit tests for Image to Excel/Word Converter backend
"""

import pytest
import os
from pathlib import Path
from fastapi.testclient import TestClient
from backend.main import app, is_allowed_file, validate_image

client = TestClient(app)


class TestFileValidation:
    """Test file validation functions"""

    def test_allowed_file_valid_extension(self):
        assert is_allowed_file("document.pdf") == True
        assert is_allowed_file("photo.jpg") == True
        assert is_allowed_file("image.png") == True

    def test_allowed_file_invalid_extension(self):
        assert is_allowed_file("script.exe") == False
        assert is_allowed_file("archive.zip") == False
        assert is_allowed_file("file.txt") == False

    def test_allowed_file_no_extension(self):
        assert is_allowed_file("noextension") == False


class TestEndpoints:
    """Test FastAPI endpoints"""

    def test_root_endpoint(self):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "version" in data

    def test_upload_missing_file(self):
        response = client.post("/api/upload")
        assert response.status_code == 422  # Unprocessable Entity

    def test_export_invalid_format(self):
        response = client.post("/api/export", json={
            "format": "pdf",  # Invalid
            "data": {"text": "test"},
            "filename": "test"
        })
        assert response.status_code == 400
        assert "Invalid format" in response.json()["error"]


class TestRateLimiting:
    """Test rate limiting functionality"""

    def test_rate_limit_not_exceeded(self):
        # Make a few requests (should succeed)
        for _ in range(5):
            response = client.get("/")
            assert response.status_code == 200

    def test_health_check(self):
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
