import logging
import os
from datetime import datetime

def setup_logger():
    """Setup logger configuration"""
    
    # Create logs directory if it doesn't exist
    if not os.path.exists("logs"):
        os.makedirs("logs")
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/app.log'),
            logging.StreamHandler()  # Also log to console
        ]
    )
    
    return logging.getLogger(__name__)

def log_request(endpoint: str, data: dict = None):
    """Log API requests"""
    logger = logging.getLogger(__name__)
    logger.info(f"API Request: {endpoint} - Data: {data}")

def log_error(error: Exception, context: str = ""):
    """Log errors with context"""
    logger = logging.getLogger(__name__)
    logger.error(f"Error in {context}: {str(error)}", exc_info=True)

def log_success(operation: str, details: str = ""):
    """Log successful operations"""
    logger = logging.getLogger(__name__)
    logger.info(f"Success: {operation} - {details}")

# Initialize logger
logger = setup_logger()