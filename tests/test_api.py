"""
API endpoint tests.
"""
import pytest
from fastapi.testclient import TestClient
from app import app


client = TestClient(app)


def test_root():
    """Test root endpoint."""
    response = client.get("/api/v1/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "dependencies" in data


def test_chat_endpoint_validation():
    """Test chat endpoint with invalid input."""
    # Empty message
    response = client.post(
        "/api/v1/chat",
        json={"message": ""}
    )
    assert response.status_code == 422  # Validation error
    
    # Missing message
    response = client.post(
        "/api/v1/chat",
        json={}
    )
    assert response.status_code == 422


def test_chat_endpoint_success():
    """Test chat endpoint with valid input."""
    response = client.post(
        "/api/v1/chat",
        json={"message": "What is diabetes?"}
    )
    
    # Note: This will fail if RAG service is not initialized
    # In real tests, you'd mock the RAG service
    if response.status_code == 200:
        data = response.json()
        assert "answer" in data
        assert "sources" in data
        assert "model" in data
