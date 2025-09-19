from pinecone import Pinecone, ServerlessSpec
from typing import List, Dict, Any
from config.settings import settings
from utils.logger import logger, log_error, log_success

class VectorStore:
    """Pinecone vector database operations"""
    
    def __init__(self):
        self.api_key = settings.PINECONE_API_KEY
        self.environment = settings.PINECONE_ENVIRONMENT
        self.index_name = settings.PINECONE_INDEX_NAME
        self.pc = None
        self.index = None
        
        self._initialize_pinecone()
    
    def _initialize_pinecone(self):
        """Initialize Pinecone connection"""
        try:
            # Initialize Pinecone client
            self.pc = Pinecone(api_key=self.api_key)
            
            # Check if index exists, create if not
            existing_indexes = self.pc.list_indexes().names()
            
            if self.index_name not in existing_indexes:
                logger.info(f"Creating new Pinecone index: {self.index_name}")
                self.pc.create_index(
                    name=self.index_name,
                    dimension=768,  # all-mpnet-base-v2 embedding dimension
                    metric='cosine',
                    spec=ServerlessSpec(
                        cloud='aws',
                        region='us-east-1'  # Change this to your preferred region
                    )
                )
            
            # Connect to index
            self.index = self.pc.Index(self.index_name)
            log_success("Pinecone initialization", f"Connected to index: {self.index_name}")
            
        except Exception as e:
            log_error(e, "Pinecone initialization")
            raise Exception(f"Failed to initialize Pinecone: {str(e)}")
    
    def clear_index(self):
        """Clear all vectors from the index"""
        try:
            logger.info("Clearing existing vectors from Pinecone index")
            
            # First check if there are any vectors to delete
            try:
                stats = self.index.describe_index_stats()
                total_vectors = stats.get('total_vector_count', 0)
                
                if total_vectors == 0:
                    logger.info("Index is already empty - nothing to clear")
                    return
                    
                # Delete all vectors
                self.index.delete(delete_all=True)
                log_success("Index clearing", "All vectors removed from index")
                
            except Exception as inner_e:
                # Handle namespace not found or other 404 errors gracefully
                if "Namespace not found" in str(inner_e) or "404" in str(inner_e):
                    logger.info("Namespace doesn't exist or is empty - treating as already cleared")
                    return
                else:
                    raise inner_e
            
        except Exception as e:
            # Only log as error if it's not a namespace issue
            if "Namespace not found" in str(e) or "404" in str(e):
                logger.info("Index namespace doesn't exist - no clearing needed")
                return
            else:
                log_error(e, "Index clearing")
                raise Exception(f"Failed to clear index: {str(e)}")
    
    def store_embeddings(self, texts: List[str], embeddings: List[List[float]], url: str):
        """Store text chunks and their embeddings in Pinecone"""
        try:
            logger.info(f"Storing {len(embeddings)} embeddings in Pinecone")
            
            # Prepare vectors for upsert
            vectors = []
            for i, (text, embedding) in enumerate(zip(texts, embeddings)):
                vector_id = f"chunk_{i}"
                metadata = {
                    "text": text,
                    "source_url": url,
                    "chunk_index": i
                }
                
                vectors.append({
                    "id": vector_id,
                    "values": embedding,
                    "metadata": metadata
                })
            
            # Upsert vectors in batches (Pinecone recommends batch size of 100)
            batch_size = 100
            for i in range(0, len(vectors), batch_size):
                batch = vectors[i:i + batch_size]
                self.index.upsert(vectors=batch)
                logger.info(f"Uploaded batch {i//batch_size + 1}")
            
            log_success("Vector storage", f"Stored {len(vectors)} vectors for URL: {url}")
            
        except Exception as e:
            log_error(e, "Vector storage")
            raise Exception(f"Failed to store embeddings: {str(e)}")
    
    def search_similar(self, query_embedding: List[float], top_k: int = 3) -> List[Dict[str, Any]]:
        """Search for similar vectors in Pinecone"""
        try:
            logger.info(f"Searching for top {top_k} similar vectors")
            
            # Query Pinecone
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True
            )
            
            # Extract relevant information
            matches = []
            for match in results['matches']:
                matches.append({
                    "text": match['metadata']['text'],
                    "score": match['score'],
                    "source_url": match['metadata']['source_url'],
                    "chunk_index": match['metadata']['chunk_index']
                })
            
            log_success("Vector search", f"Found {len(matches)} similar chunks")
            return matches
            
        except Exception as e:
            log_error(e, "Vector search")
            raise Exception(f"Failed to search vectors: {str(e)}")
    
    def get_index_stats(self) -> Dict[str, Any]:
        """Get statistics about the current index"""
        try:
            stats = self.index.describe_index_stats()
            
            # Convert to a simple dictionary with only serializable data
            return {
                "total_vector_count": stats.get('total_vector_count', 0),
                "dimension": getattr(stats, 'dimension', 768),
                "index_fullness": stats.get('index_fullness', 0.0)
            }
            
        except Exception as e:
            log_error(e, "Getting index stats")
            return {"error": str(e), "total_vector_count": 0}