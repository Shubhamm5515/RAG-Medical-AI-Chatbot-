"""
FastAPI Medical Chatbot Application - Production Grade
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
from src.api.routes import router
from src.api.middleware import LoggingMiddleware, ErrorHandlingMiddleware
from src.core.config import get_settings
from src.core.logging_config import logger
from src.services.rag_service import get_rag_service
import os


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    # Startup
    logger.info("Starting Medical Chatbot API...")
    settings = get_settings()
    
    # Initialize RAG service
    try:
        rag_service = await get_rag_service()
        logger.info("RAG service initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize RAG service: {str(e)}")
        raise
    
    logger.info(f"Application started successfully on {settings.host}:{settings.port}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Medical Chatbot API...")


# Initialize FastAPI app
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Production-grade Medical Chatbot API with RAG capabilities",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware
app.add_middleware(LoggingMiddleware)
app.add_middleware(ErrorHandlingMiddleware)

# Include API routes
app.include_router(router, prefix="/api/v1")

# Serve static files
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve the chat UI
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def serve_chat_ui():
    """Serve the chat UI HTML page."""
    try:
        template_path = "templates/chat.html"
        logger.info(f"Attempting to serve template from: {template_path}")
        
        if not os.path.exists(template_path):
            logger.error(f"Template not found at: {template_path}")
            return HTMLResponse(
                content="""
                <html>
                    <head><title>Medical Chatbot API</title></head>
                    <body>
                        <h1>Medical Chatbot API</h1>
                        <p>Template file not found. Please check the templates directory.</p>
                        <p><a href='/docs'>View API Documentation</a></p>
                        <p><a href='/api/v1/health'>Check Health Status</a></p>
                    </body>
                </html>
                """,
                status_code=200
            )
        
        with open(template_path, "r", encoding="utf-8") as f:
            content = f.read()
            logger.info("Template loaded successfully")
            return HTMLResponse(content=content)
            
    except Exception as e:
        logger.error(f"Error serving template: {str(e)}")
        return HTMLResponse(
            content=f"""
            <html>
                <head><title>Medical Chatbot API</title></head>
                <body>
                    <h1>Medical Chatbot API</h1>
                    <p>Error loading template: {str(e)}</p>
                    <p><a href='/docs'>View API Documentation</a></p>
                    <p><a href='/api/v1/health'>Check Health Status</a></p>
                </body>
            </html>
            """,
            status_code=200
        )


@app.get("/test", include_in_schema=False)
async def test_endpoint():
    """Simple test endpoint to verify server is running."""
    return {
        "status": "ok",
        "message": "Server is running!",
        "version": settings.app_version,
        "endpoints": {
            "chat_ui": "http://localhost:8080/",
            "api_docs": "http://localhost:8080/docs",
            "health": "http://localhost:8080/api/v1/health",
            "chat_api": "http://localhost:8080/api/v1/chat"
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    # Display startup information
    print("\n" + "="*60)
    print("🚀 Starting Medical Chatbot API")
    print("="*60)
    print(f"📍 Server binding to: {settings.host}:{settings.port}")
    print(f"🌐 Access the application at:")
    print(f"   • Chat UI:        http://localhost:{settings.port}")
    print(f"   • API Docs:       http://localhost:{settings.port}/docs")
    print(f"   • ReDoc:          http://localhost:{settings.port}/redoc")
    print(f"   • Health Check:   http://localhost:{settings.port}/api/v1/health")
    print(f"   • Test Endpoint:  http://localhost:{settings.port}/test")
    print("\n⚠️  IMPORTANT: Use 'localhost' or '127.0.0.1' in your browser,")
    print(f"   NOT '0.0.0.0' (that's the server binding address)")
    print("="*60 + "\n")
    
    uvicorn.run(
        "app:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
