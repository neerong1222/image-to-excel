"""
Table Detection and Extraction
Detects tables in images using contour detection and structure analysis
"""

import logging
from typing import List, Dict, Any
import cv2
import numpy as np
import pytesseract

logger = logging.getLogger(__name__)


class TableDetector:
    """
    Detects and extracts tables from images
    Uses contour detection and heuristics to identify table cells
    """
    
    def __init__(self, min_table_size: int = 50):
        """Initialize table detector"""
        self.min_table_size = min_table_size
        logger.info("Table Detector initialized")
    
    def detect_and_extract(self, image_path: str) -> List[Dict[str, Any]]:
        """
        Detect tables in image and extract data
        
        Args:
            image_path: Path to image file
        
        Returns:
            List of detected tables with extracted data
        """
        try:
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            # Preprocess for table detection
            processed = self._preprocess_for_table_detection(image)
            
            # Detect table regions
            table_regions = self._detect_table_regions(processed)
            
            # Extract data from each table
            tables = []
            for i, region_bbox in enumerate(table_regions):
                try:
                    table_data = self._extract_table_data(image, region_bbox)
                    if table_data['rows']:
                        tables.append({
                            'id': i,
                            'data': table_data['rows'],
                            'bbox': {
                                'x': int(region_bbox[0]),
                                'y': int(region_bbox[1]),
                                'width': int(region_bbox[2]),
                                'height': int(region_bbox[3])
                            },
                            'confidence': table_data['confidence']
                        })
                except Exception as e:
                    logger.warning(f"Error extracting table {i}: {str(e)}")
                    continue
            
            logger.info(f"Detected {len(tables)} tables")
            return tables
        
        except Exception as e:
            logger.error(f"Error detecting tables: {str(e)}", exc_info=True)
            return []
    
    def _preprocess_for_table_detection(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image specifically for table detection
        
        Args:
            image: OpenCV image
        
        Returns:
            Preprocessed binary image
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(gray)
        
        # Adaptive thresholding
        binary = cv2.adaptiveThreshold(
            denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Invert
        inverted = cv2.bitwise_not(binary)
        
        return inverted
    
    def _detect_table_regions(self, image: np.ndarray) -> List[tuple]:
        """
        Detect table regions using contour analysis
        
        Args:
            image: Preprocessed binary image
        
        Returns:
            List of bounding boxes (x, y, w, h) for detected tables
        """
        contours, _ = cv2.findContours(image, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
        table_regions = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            
            # Filter by size and aspect ratio
            if w > self.min_table_size and h > self.min_table_size:
                area = w * h
                if area > 1000:  # Minimum area
                    table_regions.append((x, y, w, h))
        
        # Sort by position (top to bottom, left to right)
        table_regions.sort(key=lambda r: (r[1], r[0]))
        
        return table_regions
    
    def _extract_table_data(self, image: np.ndarray, bbox: tuple) -> Dict[str, Any]:
        """
        Extract cell data from table region
        
        Args:
            image: Original image
            bbox: Bounding box (x, y, w, h)
        
        Returns:
            Dictionary with table rows and confidence
        """
        x, y, w, h = bbox
        region = image[y:y+h, x:x+w]
        
        # Extract text from entire region first
        full_text = pytesseract.image_to_string(region)
        
        # Try to detect individual cells (simplified approach)
        # In production, use more sophisticated grid detection
        gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
        
        # Detect horizontal and vertical lines
        horizontal_lines = self._detect_lines(gray, 'horizontal')
        vertical_lines = self._detect_lines(gray, 'vertical')
        
        # If no lines detected, treat as single cell
        if not horizontal_lines or not vertical_lines:
            rows = [[full_text.strip()]]
            confidence = 0.5
        else:
            # Build grid from lines
            rows = self._build_grid_from_lines(region, horizontal_lines, vertical_lines)
            confidence = 0.8
        
        return {
            'rows': rows,
            'confidence': confidence
        }
    
    def _detect_lines(self, image: np.ndarray, direction: str) -> List[int]:
        """
        Detect horizontal or vertical lines
        
        Args:
            image: Grayscale image
            direction: 'horizontal' or 'vertical'
        
        Returns:
            List of line positions
        """
        if direction == 'horizontal':
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (30, 1))
        else:
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 30))
        
        morph = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
        lines = cv2.HoughLinesP(morph, 1, np.pi/180, 50, minLineLength=30, maxLineGap=10)
        
        if lines is None:
            return []
        
        positions = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            if direction == 'horizontal':
                positions.append((y1 + y2) // 2)
            else:
                positions.append((x1 + x2) // 2)
        
        return sorted(list(set(positions)))
    
    def _build_grid_from_lines(
        self,
        image: np.ndarray,
        h_lines: List[int],
        v_lines: List[int]
    ) -> List[List[str]]:
        """
        Extract cell text from grid defined by lines
        
        Args:
            image: Image region
            h_lines: Horizontal line positions
            v_lines: Vertical line positions
        
        Returns:
            2D grid of cell texts
        """
        rows = []
        
        h_lines = [0] + sorted(h_lines) + [image.shape[0]]
        v_lines = [0] + sorted(v_lines) + [image.shape[1]]
        
        for i in range(len(h_lines) - 1):
            row = []
            for j in range(len(v_lines) - 1):
                y1, y2 = h_lines[i], h_lines[i + 1]
                x1, x2 = v_lines[j], v_lines[j + 1]
                
                cell = image[y1:y2, x1:x2]
                text = pytesseract.image_to_string(cell).strip()
                row.append(text if text else '')
            
            rows.append(row)
        
        return rows
