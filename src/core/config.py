"""
Configuration management for the Medical Chatbot application.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # API Configuration
    app_name: str = "Medical Chatbot API"
    app_version: str = "2.0.0"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000
    
    # API Keys
    pinecone_api_key: str
    openrouter_api_key: str
    
    # Pinecone Configuration
    pinecone_index_name: str = "medical-chatbot"
    pinecone_environment: str = "us-east-1"
    
    # LLM Configuration
    llm_model: str = "openai/gpt-4o"
    llm_temperature: float = 0.7
    llm_max_tokens: int = 500
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    
    # RAG Configuration
    retrieval_k: int = 3
    chunk_size: int = 500
    chunk_overlap: int = 20
    
    # Embedding Configuration
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    
    # Cache Configuration
    redis_url: Optional[str] = None
    cache_ttl: int = 3600  # 1 hour
    
    # Rate Limiting
    rate_limit_per_minute: int = 60
    
    # CORS
    cors_origins: list[str] = ["*"]
    
    # Logging
    log_level: str = "INFO"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    def __init__(self, **kwargs):
        """Initialize settings and set environment variables for compatibility."""
        super().__init__(**kwargs)
        
        # Set environment variables for libraries that expect them
        os.environ["PINECONE_API_KEY"] = self.pinecone_api_key
        os.environ["OPENAI_API_KEY"] = self.openrouter_api_key


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
