import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    # HuggingFace Configuration
    HUGGINGFACE_TOKEN = os.getenv("HUGGINGFACEHUB_API_TOKEN")
    LLM_MODEL = "openai/gpt-oss-120b"
    EMBEDDING_MODEL = "BAAI/bge-base-en-v1.5"
    
    # Pinecone Configuration
    PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
    PINECONE_ENVIRONMENT = os.getenv("PINECONE_ENVIRONMENT")
    PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "rag-articles")
    
    # Server Configuration
    HOST = os.getenv("HOST", "localhost")
    PORT = int(os.getenv("PORT", 8000))
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    # Text Processing
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    MAX_TOKENS = 768
    
    @classmethod
    def validate(cls):
        """Validate that all required environment variables are set"""
        required_vars = [
            cls.HUGGINGFACE_TOKEN,
            cls.PINECONE_API_KEY,
            cls.PINECONE_ENVIRONMENT
        ]
        
        missing_vars = []
        if not cls.HUGGINGFACE_TOKEN:
            missing_vars.append("HUGGINGFACEHUB_API_TOKEN")
        if not cls.PINECONE_API_KEY:
            missing_vars.append("PINECONE_API_KEY")
        if not cls.PINECONE_ENVIRONMENT:
            missing_vars.append("PINECONE_ENVIRONMENT")
            
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True

settings = Settings()