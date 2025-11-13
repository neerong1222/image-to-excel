"""
Security Module
File validation, sanitization, and security checks
"""

import logging
import os
import re
from pathlib import Path
from typing import Tuple

from fastapi import UploadFile

logger = logging.getLogger(__name__)


class FileValidator:
    """
    Validates uploaded files for security and integrity
    """
    
    # Allowed image formats
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff'}
    
    # MIME types
    ALLOWED_MIME_TYPES = {
        'image/jpeg',
        'image/png',
        'image/gif',
        'image/bmp',
        'image/tiff'
    }
    
    def __init__(self):
        """Initialize file validator"""
        self.max_file_size = int(os.getenv("MAX_FILE_SIZE_MB", 50)) * 1024 * 1024
        self.max_total_size = int(os.getenv("MAX_TOTAL_FILES_MB", 200)) * 1024 * 1024
        logger.info(f"File validator initialized: max file {self.max_file_size} bytes")
    
    async def validate_file(self, file: UploadFile) -> Tuple[bool, str]:
        """
        Validate uploaded file
        
        Args:
            file: UploadFile object
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Check filename
            if not file.filename:
                return False, "Filename is empty"
            
            # Check file extension
            file_ext = Path(file.filename).suffix.lower()
            if file_ext not in self.ALLOWED_EXTENSIONS:
                return False, f"File type not allowed. Allowed types: {', '.join(self.ALLOWED_EXTENSIONS)}"
            
            # Check MIME type
            if file.content_type not in self.ALLOWED_MIME_TYPES:
                return False, f"Invalid MIME type: {file.content_type}"
            
            # Read content and check size
            content = await file.read()
            file_size = len(content)
            
            if file_size == 0:
                return False, "File is empty"
            
            if file_size > self.max_file_size:
                return False, f"File too large. Max size: {self.max_file_size / 1024 / 1024:.1f} MB"
            
            # Check file header (magic bytes) to prevent spoofing
            if not self._validate_image_header(content, file_ext):
                return False, "Invalid image file: header validation failed"
            
            # Reset file position for later reading
            await file.seek(0)
            
            logger.info(f"File validation passed: {file.filename}")
            return True, ""
        
        except Exception as e:
            logger.error(f"Error validating file: {str(e)}", exc_info=True)
            return False, "Error validating file"
    
    def _validate_image_header(self, content: bytes, file_ext: str) -> bool:
        """
        Validate image file header (magic bytes)
        Prevents file type spoofing
        
        Args:
            content: File content bytes
            file_ext: File extension
        
        Returns:
            True if header is valid
        """
        if len(content) < 4:
            return False
        
        # Magic bytes for different formats
        magic_bytes = {
            '.jpg': [b'\xFF\xD8\xFF'],
            '.jpeg': [b'\xFF\xD8\xFF'],
            '.png': [b'\x89PNG'],
            '.gif': [b'GIF87a', b'GIF89a'],
            '.bmp': [b'BM'],
            '.tiff': [b'II*\x00', b'MM\x00*']
        }
        
        if file_ext not in magic_bytes:
            return True  # Allow if extension not in check list
        
        for magic in magic_bytes[file_ext]:
            if content.startswith(magic):
                return True
        
        return False


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal and injection attacks
    
    Args:
        filename: Original filename
    
    Returns:
        Sanitized filename
    """
    if not filename:
        return ""
    
    # Get filename without path
    filename = Path(filename).name
    
    # Remove path separators and other dangerous characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    filename = re.sub(r'[^\w\s\-\.]', '', filename)
    filename = re.sub(r'\s+', '_', filename)
    
    # Limit length
    max_len = 255
    if len(filename) > max_len:
        name, ext = Path(filename).stem, Path(filename).suffix
        filename = name[:max_len - len(ext)] + ext
    
    # Prevent empty result
    if not filename:
        filename = "file"
    
    return filename


def validate_content_size(content: str, max_chars: int = 1000000) -> Tuple[bool, str]:
    """
    Validate content size to prevent DoS
    
    Args:
        content: Content string
        max_chars: Maximum allowed characters
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if len(content) > max_chars:
        return False, f"Content too large. Max {max_chars} characters"
    
    return True, ""


def validate_table_structure(tables: list, max_tables: int = 100) -> Tuple[bool, str]:
    """
    Validate table structure to prevent resource exhaustion
    
    Args:
        tables: List of tables
        max_tables: Maximum allowed tables
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if len(tables) > max_tables:
        return False, f"Too many tables. Max {max_tables} allowed"
    
    for table in tables:
        if not isinstance(table, dict):
            return False, "Invalid table structure"
        
        if 'data' not in table or not isinstance(table['data'], list):
            return False, "Invalid table data"
    
    return True, ""
