import os
import time
from typing import List
from huggingface_hub import InferenceClient
from huggingface_hub.errors import HfHubHTTPError
from config.settings import settings
from utils.logger import logger, log_error, log_success
from dotenv import load_dotenv
import requests

load_dotenv()

class EmbeddingService:
    """Service for generating text embeddings using HuggingFace with robust error handling"""
    
    def __init__(self):
        self.client = InferenceClient(
            api_key=os.environ.get("HUGGINGFACEHUB_API_TOKEN")
        )
        self.model = settings.EMBEDDING_MODEL
        self.max_retries = 3
        self.retry_delay = 2  # seconds
        
        if not settings.HUGGINGFACE_TOKEN:
            raise ValueError("HuggingFace token not found in environment variables")
    
    def _wait_for_model(self, model_name: str, max_wait_time: int = 300) -> bool:
        """Wait for model to be ready if it's loading"""
        try:
            logger.info(f"Checking if model {model_name} is ready...")
            
            # Try a small test to see if model is ready
            test_response = self.client.feature_extraction(
                "test",
                model=model_name
            )
            return True
            
        except Exception as e:
            if "loading" in str(e).lower() or "503" in str(e):
                logger.info(f"Model is loading, waiting...")
                return False
            else:
                # Other errors, let the main function handle them
                raise e
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text with retry logic"""
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        
        text = text.strip()
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Generating embedding for text (length: {len(text)}) - Attempt {attempt + 1}/{self.max_retries}")
                
                # Check if model is ready (especially important for first request)
                if attempt == 0:
                    try:
                        if not self._wait_for_model(self.model):
                            logger.info("Model is loading, waiting 30 seconds...")
                            time.sleep(30)
                    except Exception:
                        pass  # Continue anyway
                
                # Use the HuggingFace inference API WITHOUT timeout parameter
                result = self.client.feature_extraction(
                    text,
                    model=self.model
                )
                
                # Debug: Log the type and structure of the result
                logger.info(f"Embedding result type: {type(result)}")
                
                # Handle the response format properly
                if result is None:
                    raise ValueError("Received None response from embedding API")
                
                # Convert numpy array or other formats to list if needed
                if hasattr(result, 'tolist'):
                    embedding = result.tolist()
                elif isinstance(result, list):
                    embedding = result
                else:
                    # Try to convert to list
                    try:
                        embedding = list(result)
                    except (TypeError, ValueError):
                        raise ValueError(f"Cannot convert embedding result to list. Type: {type(result)}")
                
                # Validate embedding dimensions
                if not isinstance(embedding, list) or len(embedding) == 0:
                    raise ValueError(f"Invalid embedding format: expected non-empty list, got {type(embedding)}")
                
                # Check if it's a nested list (batch response)
                if isinstance(embedding[0], list):
                    embedding = embedding[0]  # Take first embedding from batch
                
                # Validate dimension matches expected (768 for all-mpnet-base-v2)
                expected_dim = 768
                if len(embedding) != expected_dim:
                    logger.warning(f"Embedding dimension mismatch: expected {expected_dim}, got {len(embedding)}")
                
                # Ensure all elements are floats
                try:
                    embedding = [float(x) for x in embedding]
                except (TypeError, ValueError) as e:
                    raise ValueError(f"Cannot convert embedding elements to float: {str(e)}")
                
                log_success("Embedding generation", f"Generated {len(embedding)}-dimensional embedding on attempt {attempt + 1}")
                return embedding
                    
            except (HfHubHTTPError, requests.exceptions.Timeout, requests.exceptions.RequestException) as e:
                last_exception = e
                error_msg = str(e)
                
                # Handle specific error types
                if "504" in error_msg or "timeout" in error_msg.lower():
                    logger.warning(f"Timeout error on attempt {attempt + 1}: {error_msg}")
                elif "503" in error_msg or "loading" in error_msg.lower():
                    logger.warning(f"Model loading error on attempt {attempt + 1}: {error_msg}")
                elif "429" in error_msg or "rate limit" in error_msg.lower():
                    logger.warning(f"Rate limit error on attempt {attempt + 1}: {error_msg}")
                    # Wait longer for rate limit
                    time.sleep(self.retry_delay * 2)
                else:
                    logger.error(f"HTTP error on attempt {attempt + 1}: {error_msg}")
                
                if attempt < self.max_retries - 1:
                    wait_time = self.retry_delay * (2 ** attempt)  # Exponential backoff
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    log_error(e, "Embedding generation - All retries failed")
                    raise Exception(f"Failed to generate embedding after {self.max_retries} attempts: {error_msg}")
            
            except Exception as e:
                last_exception = e
                log_error(e, f"Embedding generation - Attempt {attempt + 1}")
                
                if attempt < self.max_retries - 1:
                    wait_time = self.retry_delay
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    raise Exception(f"Failed to generate embedding after {self.max_retries} attempts: {str(e)}")
        
        # This should never be reached, but just in case
        raise Exception(f"Failed to generate embedding: {str(last_exception)}")
    
    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts with better error handling"""
        try:
            logger.info(f"Generating embeddings for {len(texts)} text chunks")
            
            embeddings = []
            failed_count = 0
            successful_indices = []
            
            for i, text in enumerate(texts):
                try:
                    # Skip empty texts
                    if not text or not text.strip():
                        logger.warning(f"Skipping empty text chunk {i+1}")
                        failed_count += 1
                        continue
                    
                    # Add a small delay between requests to avoid rate limiting
                    if i > 0:
                        time.sleep(1)
                        
                    embedding = self.generate_embedding(text.strip())
                    embeddings.append(embedding)
                    successful_indices.append(i)
                    logger.info(f"Successfully generated embedding {i+1}/{len(texts)}")
                    
                except Exception as e:
                    log_error(e, f"Embedding generation for chunk {i+1}")
                    failed_count += 1
                    
                    # If more than 50% of embeddings fail, stop trying
                    if failed_count > len(texts) * 0.5:
                        logger.error("More than 50% of embeddings failed. Stopping batch processing.")
                        break
                    
                    continue
            
            if len(embeddings) == 0:
                raise Exception("Failed to generate any embeddings. All chunks failed.")
            
            if failed_count > 0:
                success_rate = (len(embeddings) / len(texts)) * 100
                logger.warning(f"Failed to generate embeddings for {failed_count} chunks out of {len(texts)} ({success_rate:.1f}% success rate)")
            
            log_success("Batch embedding generation", f"Generated {len(embeddings)} embeddings out of {len(texts)} texts")
            return embeddings
            
        except Exception as e:
            log_error(e, "Batch embedding generation")
            raise Exception(f"Failed to generate embeddings: {str(e)}")
    
    def generate_query_embedding(self, query: str) -> List[float]:
        """Generate embedding for search query"""
        try:
            logger.info(f"Generating query embedding: {query[:100]}...")
            
            if not query or not query.strip():
                raise ValueError("Query cannot be empty")
                
            return self.generate_embedding(query.strip())
            
        except Exception as e:
            log_error(e, "Query embedding generation")
            raise Exception(f"Failed to generate query embedding: {str(e)}")
    
    def test_connection(self) -> bool:
        """Test if the embedding service is working"""
        try:
            logger.info("Testing embedding service connection...")
            test_embedding = self.generate_embedding("test connection")
            logger.info(f"Connection test successful. Generated {len(test_embedding)}-dimensional embedding")
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {str(e)}")
            return False