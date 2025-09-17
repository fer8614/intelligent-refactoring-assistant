"""
Basic tests for the Intelligent Refactoring Assistant
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from main import app

client = TestClient(app)


def test_root_endpoint():
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "Intelligent Refactoring Assistant" in data["message"]


def test_health_check():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_service_status():
    """Test the service status endpoint"""
    response = client.get("/api/v1/status")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "services" in data


def test_analyze_repository_missing_path():
    """Test repository analysis with missing path"""
    response = client.post("/api/v1/analyze/repository", json={})
    assert response.status_code == 422  # Validation error


def test_refactor_suggest_missing_content():
    """Test refactoring suggestions with missing content"""
    response = client.post("/api/v1/refactor/suggest", json={})
    assert response.status_code == 422  # Validation error


if __name__ == "__main__":
    pytest.main([__file__])
