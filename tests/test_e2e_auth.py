import pytest
import requests
from httpx import AsyncClient
from app.main import app

BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

class TestAuthE2E:
    """End-to-end tests for authentication endpoints."""
    
    def setup_method(self):
        """Setup test data."""
        self.test_user = {
            "email": "e2e_test@example.com",
            "password": "testpass123"
        }
        self.invalid_user = {
            "email": "invalid-email",
            "password": "123"
        }
    
    def test_register_user_success(self):
        """Test successful user registration."""
        response = requests.post(f"{API_BASE}/auth/register", json=self.test_user)
        assert response.status_code == 200
        
        data = response.json()
        assert data["email"] == self.test_user["email"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
        assert data["is_active"] is True
        assert data["is_superuser"] is False
        assert "hashed_password" not in data
    
    def test_register_duplicate_user(self):
        """Test registering a user that already exists."""
        # Register first user
        response1 = requests.post(f"{API_BASE}/auth/register", json=self.test_user)
        assert response1.status_code == 200
        
        # Try to register same user again
        response2 = requests.post(f"{API_BASE}/auth/register", json=self.test_user)
        assert response2.status_code == 400
        assert "already exists" in response2.json()["detail"]
    
    def test_register_invalid_email(self):
        """Test registration with invalid email."""
        response = requests.post(f"{API_BASE}/auth/register", json=self.invalid_user)
        assert response.status_code == 422
    
    def test_login_success(self):
        """Test successful login."""
        # Register user first
        requests.post(f"{API_BASE}/auth/register", json=self.test_user)
        
        # Login
        response = requests.post(
            f"{API_BASE}/auth/login",
            data={
                "username": self.test_user["email"],
                "password": self.test_user["password"]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 0
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials."""
        response = requests.post(
            f"{API_BASE}/auth/login",
            data={
                "username": "nonexistent@example.com",
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == 401
        assert "Incorrect email or password" in response.json()["detail"]
    
    def test_login_wrong_password(self):
        """Test login with wrong password."""
        # Register user first
        requests.post(f"{API_BASE}/auth/register", json=self.test_user)
        
        # Login with wrong password
        response = requests.post(
            f"{API_BASE}/auth/login",
            data={
                "username": self.test_user["email"],
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == 401
        assert "Incorrect email or password" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_register_user_async(self):
        """Test user registration using async client."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/v1/auth/register", json=self.test_user)
            assert response.status_code == 200
            
            data = response.json()
            assert data["email"] == self.test_user["email"]
            assert "id" in data
    
    @pytest.mark.asyncio
    async def test_login_async(self):
        """Test login using async client."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Register user first
            await client.post("/api/v1/auth/register", json=self.test_user)
            
            # Login
            response = await client.post(
                "/api/v1/auth/login",
                data={
                    "username": self.test_user["email"],
                    "password": self.test_user["password"]
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "access_token" in data
            assert data["token_type"] == "bearer"
