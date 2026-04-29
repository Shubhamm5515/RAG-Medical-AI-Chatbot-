"""
Embedding service for document and query embeddings.
"""
import asyncio
from langchain_community.embeddings import HuggingFaceEmbeddings
from src.core.config import get_settings
from src.core.logging_config import logger
from src.core.exceptions import EmbeddingError


class EmbeddingService:
    """Service for managing embeddings."""
    
    def __init__(self):
        self.settings = get_settings()
        self._embeddings = None
    
    async def get_embeddings(self) -> HuggingFaceEmbeddings:
        """Get or create embeddings model."""
        if self._embeddings is None:
            try:
                logger.info(f"Loading embedding model: {self.settings.embedding_model}")
                
                # Load embeddings in thread pool to avoid blocking
                loop = asyncio.get_event_loop()
                self._embeddings = await loop.run_in_executor(
                    None,
                    lambda: HuggingFaceEmbeddings(
                        model_name=self.settings.embedding_model
                    )
                )
                
                logger.info("Embedding model loaded successfully")
                
            except Exception as e:
                logger.error(f"Failed to load embedding model: {str(e)}")
                raise EmbeddingError(f"Embedding initialization failed: {str(e)}")
        
        return self._embeddings
