"""
PDF Analysis Service
Handles all PDF processing logic including image conversion, OCR, and content analysis
"""

import os
import logging
from typing import List, Dict, Optional
from pathlib import Path

import pdf2image
import pytesseract
from PIL import Image
import cv2
import numpy as np
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFAnalyzer:
    """Service class for analyzing PDF documents using image-based processing"""
    
    def __init__(self, dpi: int = 300, thread_count: int = 4):
        """
        Initialize PDF Analyzer
        
        Args:
            dpi: Resolution for PDF to image conversion (default: 300)
            thread_count: Number of threads for image processing (default: 4)
        """
        self.dpi = dpi
        self.thread_count = thread_count
        
    def convert_pdf_to_images(self, pdf_path: str) -> List[Image.Image]:
        """
        Convert PDF pages to high-quality images
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of PIL Image objects, one per page
        """
        try:
            logger.info(f"Converting PDF to images with {self.dpi} DPI")
            images = pdf2image.convert_from_path(
                pdf_path, 
                dpi=self.dpi,
                fmt='PNG',
                thread_count=self.thread_count
            )
            logger.info(f"Successfully converted {len(images)} pages to images")
            return images
        except Exception as e:
            logger.error(f"Error converting PDF to images: {e}")
            return []
    
    def preprocess_image_for_ocr(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image for better OCR accuracy
        
        Args:
            image: PIL Image to preprocess
            
        Returns:
            Preprocessed PIL Image
        """
        try:
            # Convert PIL image to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Convert to grayscale
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            
            # Apply adaptive thresholding for optimal text recognition
            thresh = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )
            
            # Apply morphological operations to clean up the image
            kernel = np.ones((1, 1), np.uint8)
            thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            
            # Convert back to PIL Image
            return Image.fromarray(thresh)
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            return image
    
    def extract_text_from_image(self, image: Image.Image) -> str:
        """
        Extract text from a single image using OCR
        
        Args:
            image: PIL Image to extract text from
            
        Returns:
            Extracted text string
        """
        try:
            # Preprocess the image
            processed_image = self.preprocess_image_for_ocr(image)
            
            # Extract text using Tesseract with optimized configuration
            custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,;:!?()[]{}"\'-_=+<>/@#$%^&*|~`'
            
            text = pytesseract.image_to_string(
                processed_image, 
                config=custom_config,
                lang='eng'
            )
            
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from image: {e}")
            return ""
    
    def detect_tables_in_image(self, image: Image.Image) -> List[Dict]:
        """
        Detect potential tables in an image using computer vision
        
        Args:
            image: PIL Image to analyze for tables
            
        Returns:
            List of detected tables with text and confidence
        """
        tables = []
        try:
            # Convert PIL image to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            
            # Edge detection
            edges = cv2.Canny(gray, 50, 150, apertureSize=3)
            
            # Find lines using Hough transform
            lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)
            
            if lines is not None:
                # Count horizontal and vertical lines
                horizontal_lines = 0
                vertical_lines = 0
                
                for rho, theta in lines:
                    if theta < np.pi/4 or theta > 3*np.pi/4:
                        horizontal_lines += 1
                    else:
                        vertical_lines += 1
                
                # If we have a good number of lines, it might be a table
                if horizontal_lines >= 2 and vertical_lines >= 2:
                    # Extract text from this region
                    text = self.extract_text_from_image(image)
                    if text:
                        tables.append({
                            'text': text,
                            'confidence': 'high' if horizontal_lines >= 3 and vertical_lines >= 3 else 'medium'
                        })
            
            return tables
        except Exception as e:
            logger.error(f"Error detecting tables in image: {e}")
            return []
    
    def analyze_page_content(self, page_image: Image.Image, page_num: int) -> Dict:
        """
        Analyze content of a single page image
        
        Args:
            page_image: PIL Image of the page
            page_num: Page number (0-indexed)
            
        Returns:
            Dictionary containing page analysis results
        """
        try:
            # Extract text from the entire page
            page_text = self.extract_text_from_image(page_image)
            
            # Detect tables in the page
            tables = self.detect_tables_in_image(page_image)
            
            # Analyze image characteristics
            width, height = page_image.size
            aspect_ratio = width / height
            
            # Determine if page contains mostly text, tables, or mixed content
            content_type = "text"
            if tables:
                content_type = "mixed" if page_text else "tables"
            elif not page_text:
                content_type = "images_only"
            
            return {
                'page_number': page_num + 1,
                'dimensions': f"{width}x{height}",
                'aspect_ratio': round(aspect_ratio, 2),
                'content_type': content_type,
                'text_content': page_text,
                'tables': tables,
                'text_length': len(page_text)
            }
        except Exception as e:
            logger.error(f"Error analyzing page {page_num + 1}: {e}")
            return {
                'page_number': page_num + 1,
                'error': str(e)
            }
    
    def process_pdf(self, pdf_path: str) -> Dict:
        """
        Process PDF by converting each page to image and analyzing content
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing processing results and analysis
        """
        try:
            logger.info(f"Starting PDF analysis for: {pdf_path}")
            
            # Convert PDF to images
            page_images = self.convert_pdf_to_images(pdf_path)
            
            if not page_images:
                return {'error': 'Failed to convert PDF to images'}
            
            # Analyze each page
            pages_analysis = []
            total_text = ""
            
            for page_num, page_image in enumerate(page_images):
                logger.info(f"Analyzing page {page_num + 1}/{len(page_images)}")
                page_analysis = self.analyze_page_content(page_image, page_num)
                pages_analysis.append(page_analysis)
                
                # Accumulate text content
                if page_analysis.get('text_content'):
                    total_text += f"\n--- Page {page_analysis['page_number']} ---\n"
                    total_text += page_analysis['text_content']
                    total_text += "\n"
                
                # Add table content
                for table in page_analysis.get('tables', []):
                    total_text += f"\n--- Page {page_analysis['page_number']} Table ---\n"
                    total_text += table['text']
                    total_text += "\n"
            
            result = {
                'total_pages': len(page_images),
                'pages_analysis': pages_analysis,
                'combined_text': total_text,
                'processing_method': 'image_based_ocr'
            }
            
            logger.info(f"PDF analysis completed successfully. {len(page_images)} pages processed.")
            return result
            
        except Exception as e:
            logger.error(f"Error processing PDF: {e}")
            return {'error': f'Processing failed: {str(e)}'}
    
    def validate_pdf(self, pdf_path: str) -> Dict[str, any]:
        """
        Validate PDF file for processing
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary with validation results
        """
        try:
            # Check if file exists
            if not os.path.exists(pdf_path):
                return {'valid': False, 'error': 'File does not exist'}
            
            # Check file size (50MB limit)
            file_size = os.path.getsize(pdf_path)
            max_size = 50 * 1024 * 1024  # 50MB in bytes
            if file_size > max_size:
                return {
                    'valid': False, 
                    'error': f'File too large: {file_size / (1024*1024):.1f}MB (max 50MB)'
                }
            
            # Check page count (100 page limit)
            try:
                page_images = self.convert_pdf_to_images(pdf_path)
                page_count = len(page_images)
                if page_count > 100:
                    return {
                        'valid': False, 
                        'error': f'PDF too long: {page_count} pages (max 100)'
                    }
                
                return {
                    'valid': True,
                    'file_size': file_size,
                    'page_count': page_count
                }
                
            except Exception as e:
                return {
                    'valid': False, 
                    'error': f'Error checking page count: {str(e)}'
                }
                
        except Exception as e:
            return {'valid': False, 'error': f'Validation error: {str(e)}'}
