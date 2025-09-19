import uvicorn
import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from config.settings import settings
from routes import router
from utils.logger import logger, setup_logger

# Initialize logger
setup_logger()

# Create FastAPI application
app = FastAPI(
    title="RAG AI Agent",
    description="AI agent for article analysis using RAG (Retrieval Augmented Generation)",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api/v1")

# Get the directory where main.py is located
BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

# Verify frontend directory exists
if not FRONTEND_DIR.exists():
    logger.error(f"Frontend directory not found at {FRONTEND_DIR}")
    raise FileNotFoundError(f"Frontend directory not found at {FRONTEND_DIR}")

# Mount static files with absolute path
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

@app.get("/")
async def serve_frontend():
    """Serve the frontend HTML file"""
    html_file = FRONTEND_DIR / "index.html"
    if not html_file.exists():
        logger.error(f"index.html not found at {html_file}")
        return HTMLResponse(content="<h1>Frontend files not found</h1>", status_code=404)
    return FileResponse(str(html_file))

@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    try:
        # Validate settings
        settings.validate()
        logger.info("RAG AI Agent starting up...")
        logger.info(f"Server will run on {settings.HOST}:{settings.PORT}")
        logger.info("All services initialized successfully")
        
    except Exception as e:
        logger.error(f"Startup error: {str(e)}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info("RAG AI Agent shutting down...")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )