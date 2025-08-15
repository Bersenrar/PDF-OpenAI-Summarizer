"""
AI Summarization Service
Handles OpenAI API interactions and summary generation
"""

import os
import logging
from typing import Dict, Optional
from openai import OpenAI

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AISummarizer:
    """Service class for generating AI-powered summaries using OpenAI"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize AI Summarizer
        
        Args:
            api_key: OpenAI API key (if not provided, will use environment variable)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        
        self.client = OpenAI(api_key=self.api_key)
        logger.info("AI Summarizer initialized successfully")
    
    def generate_summary(self, content: str, page_count: int, max_tokens: int = 2000) -> Dict:
        """
        Generate AI summary from extracted content
        
        Args:
            content: Extracted text content from PDF
            page_count: Number of pages in the document
            max_tokens: Maximum tokens for the summary (default: 2000)
            
        Returns:
            Dictionary containing summary and metadata
        """
        try:
            logger.info(f"Generating AI summary for {page_count} pages")
            
            # Truncate content if too long for OpenAI API
            if len(content) > max_tokens * 4:  # Rough estimate: 1 token ≈ 4 characters
                content = content[:max_tokens * 4] + "\n\n[Content truncated due to length]"
                logger.info("Content truncated to fit API limits")
            
            # Enhanced prompt for image-based analysis
            system_prompt = """You are an expert document analyst that creates comprehensive, well-structured summaries of PDF documents processed as images.

Your analysis should include:
1. **Page-by-Page Analysis**: Summary of each page's content and layout
2. **Content Types Identified**: Text, tables, diagrams, and mixed content
3. **Key Information**: Important data, trends, and insights extracted
4. **Visual Elements**: Description of charts, diagrams, and complex layouts
5. **Overall Summary**: Executive summary combining all findings

Focus on extracting actionable insights from the visual representation of the document."""

            user_prompt = f"Please analyze and summarize the following PDF content extracted from images. The document has {page_count} pages:\n\n{content}"
            
            logger.info("Sending request to OpenAI API")
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.3
            )
            
            summary = response.choices[0].message.content
            
            result = {
                'summary': summary,
                'model_used': 'gpt-3.5-turbo',
                'tokens_used': response.usage.total_tokens if response.usage else None,
                'processing_method': 'image_based_ai_analysis'
            }
            
            logger.info(f"AI summary generated successfully. Summary length: {len(summary)} characters")
            return result
            
        except Exception as e:
            logger.error(f"Error generating AI summary: {e}")
            return {
                'error': f'AI summary generation failed: {str(e)}',
                'processing_method': 'image_based_ai_analysis'
            }
    
    def validate_api_key(self) -> bool:
        """
        Validate OpenAI API key
        
        Returns:
            True if API key is valid, False otherwise
        """
        try:
            # Try to make a simple API call to validate the key
            response = self.client.models.list()
            logger.info("OpenAI API key validation successful")
            return True
        except Exception as e:
            logger.error(f"OpenAI API key validation failed: {e}")
            return False
