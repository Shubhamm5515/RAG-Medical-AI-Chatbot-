"""
API routes for the Medical Chatbot.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from src.models.schemas import ChatRequest, ChatResponse, HealthResponse, ErrorResponse
from src.services.rag_service import get_rag_service, RAGService
from src.core.config import get_settings
from src.core.logging_config import logger
from src.core.exceptions import MedicalChatbotException
from datetime import datetime
import uuid


router = APIRouter()


@router.get("/", tags=["General"])
async def root():
    """Root endpoint."""
    return {
        "message": "Medical Chatbot API",
        "version": get_settings().app_version,
        "docs": "/docs",
        "health": "/health"
    }


@router.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """
    Health check endpoint for monitoring.
    
    Returns service status and dependency health.
    """
    settings = get_settings()
    
    dependencies = {
        "pinecone": "healthy",
        "openrouter": "healthy",
        "embeddings": "healthy"
    }
    
    # You can add actual health checks here
    
    return HealthResponse(
        status="healthy",
        version=settings.app_version,
        dependencies=dependencies
    )


@router.post(
    "/chat",
    response_model=ChatResponse,
    tags=["Chat"],
    summary="Send a message to the medical chatbot",
    description="Send a medical question and receive an AI-generated answer with sources."
)
async def chat(
    request: ChatRequest,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Chat endpoint for medical questions.
    
    Args:
        request: ChatRequest with user message
        rag_service: Injected RAG service
        
    Returns:
        ChatResponse with answer and source documents
    """
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        logger.info(f"Chat request received - Session: {session_id}")
        
        # Generate response
        response = await rag_service.generate_response(
            message=request.message,
            session_id=session_id
        )
        
        return response
        
    except MedicalChatbotException as e:
        logger.error(f"Application error: {e.message}")
        raise HTTPException(
            status_code=e.status_code,
            detail={
                "error": e.__class__.__name__,
                "message": e.message,
                "details": e.details
            }
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "InternalServerError",
                "message": "An unexpected error occurred",
                "details": {}
            }
        )


@router.post(
    "/chat/stream",
    tags=["Chat"],
    summary="Stream chat response",
    description="Send a medical question and receive a streaming AI-generated answer."
)
async def chat_stream(
    request: ChatRequest,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Streaming chat endpoint for medical questions.
    
    Args:
        request: ChatRequest with user message
        rag_service: Injected RAG service
        
    Returns:
        Streaming response with answer chunks
    """
    try:
        session_id = request.session_id or str(uuid.uuid4())
        
        logger.info(f"Streaming chat request received - Session: {session_id}")
        
        async def generate():
            try:
                async for chunk in rag_service.generate_streaming_response(
                    message=request.message,
                    session_id=session_id
                ):
                    yield chunk
            except Exception as e:
                logger.error(f"Streaming error: {str(e)}")
                yield f"\n\nError: {str(e)}"
        
        return StreamingResponse(
            generate(),
            media_type="text/plain"
        )
        
    except MedicalChatbotException as e:
        logger.error(f"Application error: {e.message}")
        raise HTTPException(
            status_code=e.status_code,
            detail={
                "error": e.__class__.__name__,
                "message": e.message,
                "details": e.details
            }
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "InternalServerError",
                "message": "An unexpected error occurred",
                "details": {}
            }
        )
