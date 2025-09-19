from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
from services.web_scrap import WebScraper
from services.embedding_service import EmbeddingService
from services.vector_store import VectorStore
from services.ai_service import AIService
from utils.text_processor import TextProcessor
from config.settings import settings
from utils.logger import logger, log_request, log_error, log_success

# Initialize services
web_scraper = WebScraper()
embedding_service = EmbeddingService()
vector_store = VectorStore()
ai_service = AIService()
text_processor = TextProcessor()

# Create router
router = APIRouter()

# Request models
class ArticleUploadRequest(BaseModel):
    url: str

class QuestionRequest(BaseModel):
    question: str

class StatusResponse(BaseModel):
    status: str
    message: str
    details: Optional[dict] = None

# NEW: Add proper model for status endpoint
class SystemStatusResponse(BaseModel):
    status: str
    message: str
    index_stats: Optional[Dict[str, Any]] = None
    models: Optional[Dict[str, str]] = None

class QuestionResponse(BaseModel):
    status: str
    question: Optional[str] = None
    answer: Optional[str] = None
    message: Optional[str] = None
    sources: Optional[list] = None

@router.post("/upload-article", response_model=StatusResponse)
async def upload_article(request: ArticleUploadRequest):
    """Upload and process a web article"""
    try:
        log_request("upload-article", {"url": request.url})
        
        # Clear existing embeddings
        vector_store.clear_index()
        logger.info("Cleared existing embeddings")
        
        # Scrape article content
        article_text = web_scraper.fetch_content(request.url)
        
        # Chunk the text
        text_chunks = text_processor.chunk_text(article_text)
        logger.info(f"Text split into {len(text_chunks)} chunks")
        
        # Generate embeddings
        embeddings = embedding_service.generate_embeddings_batch(text_chunks)
        
        # Filter out failed chunks - only keep successful ones
        successful_chunks = []
        successful_embeddings = []
        
        # Since some embeddings might fail, we need to match successful ones
        if len(embeddings) != len(text_chunks):
            logger.warning(f"Embedding generation had some failures. Expected {len(text_chunks)}, got {len(embeddings)}")
            
            # If we have any successful embeddings, use them
            if len(embeddings) > 0:
                # Take the first N chunks that correspond to successful embeddings
                successful_chunks = text_chunks[:len(embeddings)]
                successful_embeddings = embeddings
                logger.info(f"Using {len(successful_embeddings)} successful embeddings out of {len(text_chunks)} chunks")
            else:
                raise Exception("All embedding generations failed. No embeddings were created.")
        else:
            successful_chunks = text_chunks
            successful_embeddings = embeddings
        
        # Store in Pinecone only the successful ones
        if len(successful_embeddings) > 0:
            vector_store.store_embeddings(successful_chunks, successful_embeddings, request.url)
        else:
            raise Exception("No embeddings to store")
        
        # Generate summary using original article text
        summary = ai_service.generate_summary(article_text)
        
        log_success("Article upload", f"Successfully processed article from {request.url}")
        
        return StatusResponse(
            status="success",
            message="Article uploaded and processed successfully",
            details={
                "url": request.url,
                "total_chunks": len(text_chunks),
                "successful_chunks": len(successful_chunks),
                "embeddings_stored": len(successful_embeddings),
                "summary": summary
            }
        )
        
    except Exception as e:
        log_error(e, "Article upload")
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post("/ask-question", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest):
    """Ask a question about the uploaded article"""
    try:
        log_request("ask-question", {"question": request.question})
        
        # Generate query embedding
        query_embedding = embedding_service.generate_query_embedding(request.question)
        
        # Search for similar chunks
        similar_chunks = vector_store.search_similar(query_embedding, top_k=3)
        
        if not similar_chunks:
            return QuestionResponse(
                status="error",
                message="No relevant content found. Please upload an article first.",
                answer=None
            )
        
        # Generate AI response
        answer = ai_service.generate_response(request.question, similar_chunks)
        
        log_success("Question answering", f"Generated answer for: {request.question}")
        
        return QuestionResponse(
            status="success",
            question=request.question,
            answer=answer,
            sources=[
                {
                    "text_preview": chunk["text"][:200] + "..." if len(chunk["text"]) > 200 else chunk["text"],
                    "relevance_score": chunk["score"],
                    "source_url": chunk["source_url"]
                }
                for chunk in similar_chunks
            ]
        )
        
    except Exception as e:
        log_error(e, "Question answering")
        raise HTTPException(status_code=500, detail=str(e))

# FIXED: Proper response model for status endpoint
@router.get("/status", response_model=SystemStatusResponse)
async def get_status():
    """Get system status and index information"""
    try:
        log_request("status")
        
        # Get index stats and safely convert to dict
        index_stats_raw = vector_store.get_index_stats()
        
        # Safely extract only serializable data
        index_stats = {
            "dimension": getattr(index_stats_raw, 'dimension', None),
            "metric": getattr(index_stats_raw, 'metric', None),
            "total_vector_count": getattr(index_stats_raw, 'total_vector_count', 0),
            "vector_type": getattr(index_stats_raw, 'vector_type', 'dense'),
            "name": getattr(index_stats_raw, 'name', None),
            "status": getattr(index_stats_raw, 'status', None)
        }
        
        # Remove any None values to keep response clean
        index_stats = {k: v for k, v in index_stats.items() if v is not None}
        
        return SystemStatusResponse(
            status="online",
            message="RAG system is running",
            index_stats=index_stats,
            models={
                "llm_model": settings.LLM_MODEL,
                "embedding_model": settings.EMBEDDING_MODEL
            }
        )
        
    except Exception as e:
        log_error(e, "Status check")
        return SystemStatusResponse(
            status="error",
            message=str(e),
            index_stats=None,
            models=None
        )

@router.delete("/clear-data", response_model=StatusResponse)
async def clear_data():
    """Clear all stored data"""
    try:
        log_request("clear-data")
        
        vector_store.clear_index()
        
        log_success("Data clearing", "All data cleared successfully")
        
        return StatusResponse(
            status="success",
            message="All data cleared successfully"
        )
        
    except Exception as e:
        log_error(e, "Data clearing")
        raise HTTPException(status_code=500, detail=str(e))