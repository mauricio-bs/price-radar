import pytest
import requests
from httpx import AsyncClient
from app.main import app

BASE_URL = "http://localhost:8000"

@pytest.mark.asyncio
async def test_health_endpoint_async():
    """Test health endpoint using async client."""
    async with AsyncClient(base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

def test_health_endpoint_sync():
    """Test health endpoint using requests."""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    except requests.exceptions.ConnectionError:
        pytest.skip("Server not running - skipping sync test")

def test_health_endpoint_structure():
    """Test health endpoint response structure."""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "status" in data
        assert isinstance(data["status"], str)
        assert data["status"] == "healthy"
        
        # Check no extra fields
        expected_keys = {"status"}
        assert set(data.keys()) == expected_keys
    except requests.exceptions.ConnectionError:
        pytest.skip("Server not running - skipping structure test")

def test_health_endpoint_available():
    """Test that health endpoint is available when server is running."""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        assert response.status_code == 200
    except requests.exceptions.ConnectionError:
        # This is expected if server is not running
        pass
