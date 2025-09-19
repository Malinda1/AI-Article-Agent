import re
from typing import List
from config.settings import settings
from utils.logger import logger

class TextProcessor:
    """Text processing utilities for the RAG system"""
    
    def __init__(self):
        self.chunk_size = settings.CHUNK_SIZE
        self.chunk_overlap = settings.CHUNK_OVERLAP
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        try:
            # Remove extra whitespace
            text = re.sub(r'\s+', ' ', text)
            
            # Remove special characters but keep punctuation
            text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)]', '', text)
            
            # Strip leading/trailing whitespace
            text = text.strip()
            
            logger.info(f"Text cleaned, length: {len(text)} characters")
            return text
            
        except Exception as e:
            logger.error(f"Error cleaning text: {str(e)}")
            return text
    
    def chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        try:
            if len(text) <= self.chunk_size:
                return [text]
            
            chunks = []
            start = 0
            
            while start < len(text):
                end = start + self.chunk_size
                
                # Try to end at a sentence boundary
                if end < len(text):
                    # Look for sentence endings within the last 100 characters
                    search_start = max(end - 100, start)
                    sentence_end = max(
                        text.rfind('.', search_start, end),
                        text.rfind('!', search_start, end),
                        text.rfind('?', search_start, end)
                    )
                    
                    if sentence_end > start:
                        end = sentence_end + 1
                
                chunk = text[start:end].strip()
                if chunk:
                    chunks.append(chunk)
                
                # Move start position with overlap
                start = end - self.chunk_overlap if end < len(text) else end
            
            logger.info(f"Text split into {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error chunking text: {str(e)}")
            return [text]
    
    def save_to_file(self, text: str, filename: str = "article_content.txt") -> str:
        """Save text content to file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(text)
            
            logger.info(f"Text saved to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error saving text to file: {str(e)}")
            raise