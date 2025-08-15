"""
Document Processing Service
Orchestrates the complete PDF processing workflow including analysis and summarization
"""

import os
import logging
from datetime import datetime
from typing import Dict, Optional
from pathlib import Path

from .pdf_analyzer import PDFAnalyzer
from .ai_summarizer import AISummarizer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Service class for orchestrating complete document processing workflow"""
    
    def __init__(self, pdf_analyzer: Optional[PDFAnalyzer] = None, ai_summarizer: Optional[AISummarizer] = None):
        """
        Initialize Document Processor
        
        Args:
            pdf_analyzer: PDFAnalyzer instance (will create one if not provided)
            ai_summarizer: AISummarizer instance (will create one if not provided)
        """
        self.pdf_analyzer = pdf_analyzer or PDFAnalyzer()
        self.ai_summarizer = ai_summarizer or AISummarizer()
        logger.info("Document Processor initialized successfully")
    
    async def process_document(self, file_path: str, filename: str) -> Dict:
        """
        Process a complete document workflow
        
        Args:
            file_path: Path to the PDF file
            filename: Original filename
            
        Returns:
            Dictionary containing processing results
        """
        try:
            logger.info(f"Starting document processing for: {filename}")
            
            # Step 1: Validate PDF
            validation_result = self.pdf_analyzer.validate_pdf(file_path)
            if not validation_result.get('valid', False):
                return {
                    'success': False,
                    'error': validation_result.get('error', 'Validation failed'),
                    'filename': filename,
                    'timestamp': datetime.now().isoformat()
                }
            
            logger.info(f"PDF validation passed: {validation_result.get('page_count')} pages, {validation_result.get('file_size') / (1024*1024):.1f}MB")
            
            # Step 2: Analyze PDF content
            analysis_result = self.pdf_analyzer.process_pdf(file_path)
            if 'error' in analysis_result:
                return {
                    'success': False,
                    'error': analysis_result['error'],
                    'filename': filename,
                    'timestamp': datetime.now().isoformat()
                }
            
            page_count = analysis_result.get('total_pages', 0)
            combined_text = analysis_result.get('combined_text', '')
            
            if not combined_text.strip():
                return {
                    'success': False,
                    'error': 'No content extracted from images',
                    'filename': filename,
                    'timestamp': datetime.now().isoformat()
                }
            
            logger.info(f"PDF analysis completed: {page_count} pages analyzed")
            
            # Step 3: Generate AI summary
            summary_result = self.ai_summarizer.generate_summary(combined_text, page_count)
            if 'error' in summary_result:
                return {
                    'success': False,
                    'error': summary_result['error'],
                    'filename': filename,
                    'timestamp': datetime.now().isoformat()
                }
            
            logger.info("AI summary generated successfully")
            
            # Step 4: Compile final results
            final_result = {
                'success': True,
                'filename': filename,
                'timestamp': datetime.now().isoformat(),
                'page_count': page_count,
                'file_size': validation_result.get('file_size'),
                'summary': summary_result.get('summary'),
                'processing_metadata': {
                    'pdf_analysis': analysis_result,
                    'ai_summary': summary_result,
                    'processing_method': 'image_based_workflow'
                }
            }
            
            logger.info(f"Document processing completed successfully for: {filename}")
            return final_result
            
        except Exception as e:
            logger.error(f"Error in document processing: {e}")
            return {
                'success': False,
                'error': f'Processing workflow failed: {str(e)}',
                'filename': filename,
                'timestamp': datetime.now().isoformat()
            }
    
    def cleanup_file(self, file_path: str) -> bool:
        """
        Clean up temporary file after processing
        
        Args:
            file_path: Path to file to remove
            
        Returns:
            True if cleanup successful, False otherwise
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up temporary file: {file_path}")
                return True
            return True
        except Exception as e:
            logger.error(f"Error cleaning up file {file_path}: {e}")
            return False
    
    def get_processing_status(self, processing_result: Dict) -> str:
        """
        Get human-readable processing status
        
        Args:
            processing_result: Result from process_document method
            
        Returns:
            Status string
        """
        if processing_result.get('success', False):
            return 'Completed'
        else:
            error = processing_result.get('error', 'Unknown error')
            if 'validation' in error.lower():
                return f'Failed: {error}'
            elif 'analysis' in error.lower():
                return f'Failed: {error}'
            elif 'ai summary' in error.lower():
                return f'Failed: {error}'
            else:
                return f'Failed: {error}'
    
    def get_processing_summary(self, processing_result: Dict) -> Optional[str]:
        """
        Extract summary from processing result
        
        Args:
            processing_result: Result from process_document method
            
        Returns:
            Summary string or None if not available
        """
        if processing_result.get('success', False):
            return processing_result.get('summary')
        return None
