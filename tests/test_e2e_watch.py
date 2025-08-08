import pytest
import requests
from httpx import AsyncClient
from app.main import app

BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

class TestWatchE2E:
    """End-to-end tests for watch endpoints."""
    
    def setup_method(self):
        """Setup test data."""
        self.test_user = {
            "email": "watch_test@example.com",
            "password": "testpass123"
        }
        self.valid_watch = {
            "name": "iPhone 15",
            "url": "https://www.amazon.com.br/dp/B0CM5K8K8K",
            "desired_price": 5000.0,
            "notify_email": "watch_test@example.com",
            "css_selector": ".a-price-whole"
        }
        self.invalid_watch = {
            "name": "Test Product",
            "url": "not-a-valid-url",
            "desired_price": -10.0
        }
        self.token = None
    
    def get_auth_token(self):
        """Get authentication token for tests."""
        # Register user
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
        return response.json()["access_token"]
    
    def test_create_watch_authenticated(self):
        """Test creating a watch with valid authentication."""
        token = self.get_auth_token()
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.post(f"{API_BASE}/watch", json=self.valid_watch, headers=headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["name"] == self.valid_watch["name"]
        assert data["url"] == self.valid_watch["url"]
        assert data["desired_price"] == self.valid_watch["desired_price"]
        assert data["notify_email"] == self.valid_watch["notify_email"]
        assert data["css_selector"] == self.valid_watch["css_selector"]
        assert "id" in data
        assert "user_id" in data
        assert data["is_active"] is True
        assert data["is_notified"] is False
        assert data["current_price"] is None
    
    def test_create_watch_unauthenticated(self):
        """Test creating a watch without authentication."""
        response = requests.post(f"{API_BASE}/watch", json=self.valid_watch)
        assert response.status_code == 401
        assert "Not authenticated" in response.json()["detail"]
    
    def test_create_watch_invalid_data(self):
        """Test creating a watch with invalid data."""
        token = self.get_auth_token()
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.post(f"{API_BASE}/watch", json=self.invalid_watch, headers=headers)
        assert response.status_code == 422
    
    def test_list_watches_authenticated(self):
        """Test listing watches with valid authentication."""
        token = self.get_auth_token()
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create a watch first
        requests.post(f"{API_BASE}/watch", json=self.valid_watch, headers=headers)
        
        # List watches
        response = requests.get(f"{API_BASE}/watch", headers=headers)
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        
        watch = data[0]
        assert watch["name"] == self.valid_watch["name"]
        assert watch["url"] == self.valid_watch["url"]
        assert watch["desired_price"] == self.valid_watch["desired_price"]
    
    def test_list_watches_unauthenticated(self):
        """Test listing watches without authentication."""
        response = requests.get(f"{API_BASE}/watch")
        assert response.status_code == 401
        assert "Not authenticated" in response.json()["detail"]
    
    def test_create_multiple_watches(self):
        """Test creating multiple watches for the same user."""
        token = self.get_auth_token()
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create first watch
        watch1 = self.valid_watch.copy()
        watch1["name"] = "MacBook Pro"
        watch1["url"] = "https://www.amazon.com.br/dp/B08N5WRWNW"
        watch1["desired_price"] = 8000.0
        
        response1 = requests.post(f"{API_BASE}/watch", json=watch1, headers=headers)
        assert response1.status_code == 200
        
        # Create second watch
        watch2 = self.valid_watch.copy()
        watch2["name"] = "Samsung Galaxy"
        watch2["url"] = "https://www.amazon.com.br/dp/B0CM5K8K8K"
        watch2["desired_price"] = 3000.0
        
        response2 = requests.post(f"{API_BASE}/watch", json=watch2, headers=headers)
        assert response2.status_code == 200
        
        # List all watches
        response3 = requests.get(f"{API_BASE}/watch", headers=headers)
        assert response3.status_code == 200
        
        data = response3.json()
        assert len(data) >= 2
        
        watch_names = [watch["name"] for watch in data]
        assert "MacBook Pro" in watch_names
        assert "Samsung Galaxy" in watch_names
    
    def test_watch_with_telegram_notification(self):
        """Test creating a watch with Telegram notification."""
        token = self.get_auth_token()
        headers = {"Authorization": f"Bearer {token}"}
        
        watch_with_telegram = self.valid_watch.copy()
        watch_with_telegram["notify_telegram_id"] = "123456789"
        
        response = requests.post(f"{API_BASE}/watch", json=watch_with_telegram, headers=headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["notify_telegram_id"] == "123456789"
    
    @pytest.mark.asyncio
    async def test_create_watch_async(self):
        """Test creating a watch using async client."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Register and login
            await client.post("/api/v1/auth/register", json=self.test_user)
            login_response = await client.post(
                "/api/v1/auth/login",
                data={
                    "username": self.test_user["email"],
                    "password": self.test_user["password"]
                }
            )
            token = login_response.json()["access_token"]
            
            # Create watch
            headers = {"Authorization": f"Bearer {token}"}
            response = await client.post("/api/v1/watch", json=self.valid_watch, headers=headers)
            assert response.status_code == 200
            
            data = response.json()
            assert data["name"] == self.valid_watch["name"]
    
    @pytest.mark.asyncio
    async def test_list_watches_async(self):
        """Test listing watches using async client."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Register and login
            await client.post("/api/v1/auth/register", json=self.test_user)
            login_response = await client.post(
                "/api/v1/auth/login",
                data={
                    "username": self.test_user["email"],
                    "password": self.test_user["password"]
                }
            )
            token = login_response.json()["access_token"]
            
            # Create watch
            headers = {"Authorization": f"Bearer {token}"}
            await client.post("/api/v1/watch", json=self.valid_watch, headers=headers)
            
            # List watches
            response = await client.get("/api/v1/watch", headers=headers)
            assert response.status_code == 200
            
            data = response.json()
            assert isinstance(data, list)
            assert len(data) >= 1
