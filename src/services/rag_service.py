"""
RAG (Retrieval-Augmented Generation) service with async support.
"""
import asyncio
from typing import Dict, Any, AsyncGenerator
from langchain_pinecone import PineconeVectorStore
from langchain_openai import ChatOpenAI
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from src.core.config import get_settings
from src.core.logging_config import logger
from src.core.exceptions import LLMError, VectorStoreError
from src.services.embedding_service import EmbeddingService
from src.models.schemas import ChatResponse, SourceDocument


class RAGService:
    """Service for handling RAG operations."""
    
    def __init__(self):
        self.settings = get_settings()
        self.embedding_service = EmbeddingService()
        self._vector_store = None
        self._rag_chain = None
        self._initialized = False
    
    async def initialize(self):
        """Initialize the RAG service asynchronously."""
        if self._initialized:
            return
        
        try:
            logger.info("Initializing RAG service...")
            
            # Log configuration (without sensitive data)
            logger.info(f"Pinecone Index: {self.settings.pinecone_index_name}")
            logger.info(f"LLM Model: {self.settings.llm_model}")
            logger.info(f"Embedding Model: {self.settings.embedding_model}")
            
            # Verify API keys are loaded
            if not self.settings.pinecone_api_key:
                raise VectorStoreError("Pinecone API key not found in environment")
            if not self.settings.openrouter_api_key:
                raise VectorStoreError("OpenRouter API key not found in environment")
            
            logger.info("API keys loaded successfully")
            
            # Initialize embeddings
            embeddings = await self.embedding_service.get_embeddings()
            
            # Initialize vector store
            logger.info("Connecting to Pinecone...")
            self._vector_store = PineconeVectorStore.from_existing_index(
                index_name=self.settings.pinecone_index_name,
                embedding=embeddings
            )
            logger.info("Connected to Pinecone successfully")
            
            # Initialize retriever
            retriever = self._vector_store.as_retriever(
                search_type="similarity",
                search_kwargs={"k": self.settings.retrieval_k}
            )
            
            # Initialize LLM
            logger.info("Initializing LLM...")
            llm = ChatOpenAI(
                model=self.settings.llm_model,
                temperature=self.settings.llm_temperature,
                max_tokens=self.settings.llm_max_tokens,
                openai_api_key=self.settings.openrouter_api_key,
                openai_api_base=self.settings.openrouter_base_url,
                default_headers={
                    "HTTP-Referer": f"http://{self.settings.host}:{self.settings.port}",
                    "X-Title": self.settings.app_name
                }
            )
            logger.info("LLM initialized successfully")
            
            # Create prompt template
            system_prompt = (
                "You are a Medical assistant for question-answering tasks. "
                "Use the following pieces of retrieved context to answer "
                "the question. If you don't know the answer, say that you "
                "don't know. Use three sentences maximum and keep the "
                "answer concise."
                "\n\n"
                "{context}"
            )
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "{input}"),
            ])
            
            # Create chains
            question_answer_chain = create_stuff_documents_chain(llm, prompt)
            self._rag_chain = create_retrieval_chain(retriever, question_answer_chain)
            
            self._initialized = True
            logger.info("RAG service initialized successfully")
            
        except VectorStoreError:
            raise
        except Exception as e:
            logger.error(f"Failed to initialize RAG service: {str(e)}", exc_info=True)
            raise VectorStoreError(f"RAG initialization failed: {str(e)}")
    
    async def generate_response(self, message: str, session_id: str = None) -> ChatResponse:
        """
        Generate a response for the given message.
        
        Args:
            message: User's input message
            session_id: Optional session ID for tracking
            
        Returns:
            ChatResponse with answer and sources
        """
        if not self._initialized:
            await self.initialize()
        
        try:
            logger.info(f"Processing query: {message[:100]}...")
            
            # Run the chain in a thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self._rag_chain.invoke({"input": message})
            )
            
            # Extract source documents
            sources = []
            if "context" in result:
                for doc in result["context"]:
                    sources.append(SourceDocument(
                        content=doc.page_content[:200] + "...",
                        source=doc.metadata.get("source", "Unknown"),
                        page=doc.metadata.get("page"),
                        relevance_score=doc.metadata.get("score")
                    ))
            
            response = ChatResponse(
                answer=result["answer"],
                sources=sources,
                session_id=session_id,
                model=self.settings.llm_model,
                tokens_used=None  # Can be extracted from result if available
            )
            
            logger.info("Response generated successfully")
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise LLMError(f"Failed to generate response: {str(e)}")
    
    async def generate_streaming_response(
        self,
        message: str,
        session_id: str = None
    ) -> AsyncGenerator[str, None]:
        """
        Generate a streaming response for the given message.
        
        Args:
            message: User's input message
            session_id: Optional session ID for tracking
            
        Yields:
            Chunks of the generated response
        """
        if not self._initialized:
            await self.initialize()
        
        try:
            logger.info(f"Processing streaming query: {message[:100]}...")
            
            # For streaming, we need to use the LLM directly
            # This is a simplified version - you can enhance it further
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self._rag_chain.invoke({"input": message})
            )
            
            # Simulate streaming by yielding chunks
            answer = result["answer"]
            chunk_size = 10
            for i in range(0, len(answer), chunk_size):
                chunk = answer[i:i + chunk_size]
                yield chunk
                await asyncio.sleep(0.05)  # Small delay for streaming effect
                
        except Exception as e:
            logger.error(f"Error in streaming response: {str(e)}")
            raise LLMError(f"Failed to generate streaming response: {str(e)}")


# Global service instance
_rag_service: RAGService = None


async def get_rag_service() -> RAGService:
    """Dependency injection for RAG service."""
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
        await _rag_service.initialize()
    return _rag_service
