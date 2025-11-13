"""
OCR Engine using Tesseract and Pytesseract
Extracts text from images with confidence scoring
"""

import logging
import os
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np
import pytesseract
from PIL import Image

logger = logging.getLogger(__name__)


class OCREngine:
    """
    OCR Engine for text extraction from images
    Uses Tesseract for reliable OCR with preprocessing
    """
    
    def __init__(self):
        """Initialize OCR engine"""
        # Set Tesseract path (optional, adjust for your system)
        tesseract_path = os.getenv("TESSERACT_PATH")
        if tesseract_path and Path(tesseract_path).exists():
            pytesseract.pytesseract.pytesseract_cmd = tesseract_path
        
        self.confidence_threshold = float(os.getenv("CONFIDENCE_THRESHOLD", 0.5))
        logger.info("OCR Engine initialized")
    
    def extract_text(self, image_path: str) -> Tuple[str, float]:
        """
        Extract text from image with preprocessing
        
        Args:
            image_path: Path to image file
        
        Returns:
            Tuple of (extracted_text, average_confidence)
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            # Preprocess image
            processed = self._preprocess_image(image)
            
            # Extract text with Tesseract
            data = pytesseract.image_to_data(
                processed,
                output_type=pytesseract.Output.DICT,
                lang='eng',
                config='--psm 6'  # Assume uniform text
            )
            
            # Filter by confidence and combine text
            text_parts = []
            confidences = []
            
            for i, conf in enumerate(data['conf']):
                conf_val = int(conf)
                if conf_val >= (self.confidence_threshold * 100):
                    text = data['text'][i].strip()
                    if text:
                        text_parts.append(text)
                        confidences.append(conf_val / 100.0)
            
            extracted_text = ' '.join(text_parts)
            avg_confidence = np.mean(confidences) if confidences else 0.0
            
            logger.info(f"Extracted {len(text_parts)} text elements with confidence {avg_confidence:.2f}")
            
            return extracted_text, avg_confidence
        
        except Exception as e:
            logger.error(f"Error extracting text: {str(e)}", exc_info=True)
            raise
    
    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR accuracy
        
        Args:
            image: OpenCV image
        
        Returns:
            Preprocessed image
        """
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Denoise
            denoised = cv2.fastNlMeansDenoising(gray, h=10, templateWindowSize=7, searchWindowSize=21)
            
            # Increase contrast (CLAHE)
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(denoised)
            
            # Thresholding for binarization
            _, binary = cv2.threshold(enhanced, 150, 255, cv2.THRESH_BINARY)
            
            # Dilation and erosion to clean up
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
            cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=1)
            
            return cleaned
        
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}", exc_info=True)
            return image  # Return original if preprocessing fails
    
    def extract_structured_text(self, image_path: str) -> dict:
        """
        Extract text with word-level bounding boxes
        Useful for interactive editing
        
        Args:
            image_path: Path to image file
        
        Returns:
            Dictionary with words and bounding boxes
        """
        try:
            image = cv2.imread(image_path)
            processed = self._preprocess_image(image)
            
            data = pytesseract.image_to_data(
                processed,
                output_type=pytesseract.Output.DICT,
                lang='eng'
            )
            
            words = []
            for i in range(len(data['text'])):
                text = data['text'][i].strip()
                conf = int(data['conf'][i])
                
                if text and conf >= (self.confidence_threshold * 100):
                    words.append({
                        'text': text,
                        'confidence': conf / 100.0,
                        'x': int(data['left'][i]),
                        'y': int(data['top'][i]),
                        'width': int(data['width'][i]),
                        'height': int(data['height'][i])
                    })
            
            return {'words': words}
        
        except Exception as e:
            logger.error(f"Error extracting structured text: {str(e)}", exc_info=True)
            raise
