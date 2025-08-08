import pytest
import requests
import time
from httpx import AsyncClient
from app.main import app

BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

class TestIntegrationE2E:
    """End-to-end integration tests for complete workflows."""
    
    def setup_method(self):
        """Setup test data."""
        self.test_user = {
            "email": "integration_test@example.com",
            "password": "testpass123"
        }
        self.watches = [
            {
                "name": "iPhone 15",
                "url": "https://www.amazon.com.br/dp/B0CM5K8K8K",
                "desired_price": 5000.0,
                "notify_email": "integration_test@example.com",
                "css_selector": ".a-price-whole"
            },
            {
                "name": "MacBook Pro",
                "url": "https://www.amazon.com.br/dp/B08N5WRWNW",
                "desired_price": 8000.0,
                "notify_email": "integration_test@example.com",
                "notify_telegram_id": "123456789"
            },
            {
                "name": "Samsung Galaxy",
                "url": "https://www.amazon.com.br/dp/B0CM5K8K8K",
                "desired_price": 3000.0,
                "notify_email": "integration_test@example.com"
            }
        ]
    
    def test_complete_user_workflow(self):
        """Test complete user workflow: register, login, create watches, list watches."""
        # Step 1: Register user
        register_response = requests.post(f"{API_BASE}/auth/register", json=self.test_user)
        assert register_response.status_code == 200
        user_data = register_response.json()
        assert user_data["email"] == self.test_user["email"]
        user_id = user_data["id"]
        
        # Step 2: Login and get token
        login_response = requests.post(
            f"{API_BASE}/auth/login",
            data={
                "username": self.test_user["email"],
                "password": self.test_user["password"]
            }
        )
        assert login_response.status_code == 200
        token_data = login_response.json()
        assert "access_token" in token_data
        token = token_data["access_token"]
        
        # Step 3: Create multiple watches
        headers = {"Authorization": f"Bearer {token}"}
        created_watches = []
        
        for i, watch_data in enumerate(self.watches):
            response = requests.post(f"{API_BASE}/watch", json=watch_data, headers=headers)
            assert response.status_code == 200
            watch = response.json()
            created_watches.append(watch)
            
            # Verify watch data
            assert watch["name"] == watch_data["name"]
            assert watch["url"] == watch_data["url"]
            assert watch["desired_price"] == watch_data["desired_price"]
            assert watch["user_id"] == user_id
            assert watch["is_active"] is True
            assert watch["is_notified"] is False
        
        # Step 4: List all watches
        list_response = requests.get(f"{API_BASE}/watch", headers=headers)
        assert list_response.status_code == 200
        watches_list = list_response.json()
        
        # Verify all watches are returned
        assert len(watches_list) == len(self.watches)
        
        # Verify watch names match
        created_names = [watch["name"] for watch in created_watches]
        listed_names = [watch["name"] for watch in watches_list]
        assert set(created_names) == set(listed_names)
    
    def test_multiple_users_isolation(self):
        """Test that multiple users' data is properly isolated."""
        # Create first user
        user1 = {
            "email": "user1@example.com",
            "password": "pass123"
        }
        user1_register = requests.post(f"{API_BASE}/auth/register", json=user1)
        assert user1_register.status_code == 200
        
        user1_login = requests.post(
            f"{API_BASE}/auth/login",
            data={"username": user1["email"], "password": user1["password"]}
        )
        user1_token = user1_login.json()["access_token"]
        
        # Create second user
        user2 = {
            "email": "user2@example.com",
            "password": "pass456"
        }
        user2_register = requests.post(f"{API_BASE}/auth/register", json=user2)
        assert user2_register.status_code == 200
        
        user2_login = requests.post(
            f"{API_BASE}/auth/login",
            data={"username": user2["email"], "password": user2["password"]}
        )
        user2_token = user2_login.json()["access_token"]
        
        # User 1 creates a watch
        headers1 = {"Authorization": f"Bearer {user1_token}"}
        watch1 = {
            "name": "User 1 Watch",
            "url": "https://example.com/product1",
            "desired_price": 100.0,
            "notify_email": "user1@example.com"
        }
        user1_watch_response = requests.post(f"{API_BASE}/watch", json=watch1, headers=headers1)
        assert user1_watch_response.status_code == 200
        
        # User 2 creates a different watch
        headers2 = {"Authorization": f"Bearer {user2_token}"}
        watch2 = {
            "name": "User 2 Watch",
            "url": "https://example.com/product2",
            "desired_price": 200.0,
            "notify_email": "user2@example.com"
        }
        user2_watch_response = requests.post(f"{API_BASE}/watch", json=watch2, headers=headers2)
        assert user2_watch_response.status_code == 200
        
        # User 1 should only see their own watch
        user1_list = requests.get(f"{API_BASE}/watch", headers=headers1)
        user1_watches = user1_list.json()
        assert len(user1_watches) == 1
        assert user1_watches[0]["name"] == "User 1 Watch"
        
        # User 2 should only see their own watch
        user2_list = requests.get(f"{API_BASE}/watch", headers=headers2)
        user2_watches = user2_list.json()
        assert len(user2_watches) == 1
        assert user2_watches[0]["name"] == "User 2 Watch"
    
    def test_token_validation_workflow(self):
        """Test complete token validation workflow."""
        # Register and login
        register_response = requests.post(f"{API_BASE}/auth/register", json=self.test_user)
        login_response = requests.post(
            f"{API_BASE}/auth/login",
            data={"username": self.test_user["email"], "password": self.test_user["password"]}
        )
        token = login_response.json()["access_token"]
        
        # Test valid token
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{API_BASE}/watch", headers=headers)
        assert response.status_code == 200
        
        # Test invalid token
        invalid_headers = {"Authorization": "Bearer invalid_token"}
        response2 = requests.get(f"{API_BASE}/watch", headers=invalid_headers)
        assert response2.status_code == 401
        
        # Test missing token
        response3 = requests.get(f"{API_BASE}/watch")
        assert response3.status_code == 401
    
    def test_data_persistence(self):
        """Test that data persists across requests."""
        # Register user
        requests.post(f"{API_BASE}/auth/register", json=self.test_user)
        
        # Login
        login_response = requests.post(
            f"{API_BASE}/auth/login",
            data={"username": self.test_user["email"], "password": self.test_user["password"]}
        )
        token = login_response.json()["access_token"]
        
        # Create watch
        headers = {"Authorization": f"Bearer {token}"}
        watch_data = self.watches[0]
        create_response = requests.post(f"{API_BASE}/watch", json=watch_data, headers=headers)
        watch_id = create_response.json()["id"]
        
        # Verify watch exists in subsequent request
        list_response = requests.get(f"{API_BASE}/watch", headers=headers)
        watches = list_response.json()
        
        found_watch = None
        for watch in watches:
            if watch["id"] == watch_id:
                found_watch = watch
                break
        
        assert found_watch is not None
        assert found_watch["name"] == watch_data["name"]
        assert found_watch["url"] == watch_data["url"]
    
    @pytest.mark.asyncio
    async def test_async_integration_workflow(self):
        """Test complete workflow using async client."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Register user
            register_response = await client.post("/api/v1/auth/register", json=self.test_user)
            assert register_response.status_code == 200
            
            # Login
            login_response = await client.post(
                "/api/v1/auth/login",
                data={"username": self.test_user["email"], "password": self.test_user["password"]}
            )
            assert login_response.status_code == 200
            token = login_response.json()["access_token"]
            
            # Create watch
            headers = {"Authorization": f"Bearer {token}"}
            watch_response = await client.post("/api/v1/watch", json=self.watches[0], headers=headers)
            assert watch_response.status_code == 200
            
            # List watches
            list_response = await client.get("/api/v1/watch", headers=headers)
            assert list_response.status_code == 200
            watches = list_response.json()
            assert len(watches) >= 1
    
    def test_error_recovery(self):
        """Test that the system recovers gracefully from errors."""
        # Test with invalid data, then valid data
        token = self.get_auth_token()
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try invalid watch first
        invalid_watch = {
            "name": "Test",
            "url": "not-a-valid-url",
            "desired_price": -100
        }
        invalid_response = requests.post(f"{API_BASE}/watch", json=invalid_watch, headers=headers)
        assert invalid_response.status_code == 422
        
        # Then try valid watch - should work
        valid_response = requests.post(f"{API_BASE}/watch", json=self.watches[0], headers=headers)
        assert valid_response.status_code == 200
        
        # Verify valid watch was created
        list_response = requests.get(f"{API_BASE}/watch", headers=headers)
        watches = list_response.json()
        assert len(watches) >= 1
    
    def get_auth_token(self):
        """Helper method to get auth token."""
        requests.post(f"{API_BASE}/auth/register", json=self.test_user)
        login_response = requests.post(
            f"{API_BASE}/auth/login",
            data={"username": self.test_user["email"], "password": self.test_user["password"]}
        )
        return login_response.json()["access_token"]
    
    def test_concurrent_user_operations(self):
        """Test concurrent operations from multiple users."""
        import threading
        
        results = []
        
        def user_workflow(user_num):
            try:
                # Create unique user
                user = {
                    "email": f"concurrent_user_{user_num}@example.com",
                    "password": "pass123"
                }
                
                # Register
                register_response = requests.post(f"{API_BASE}/auth/register", json=user)
                if register_response.status_code != 200:
                    results.append(f"User {user_num}: Register failed")
                    return
                
                # Login
                login_response = requests.post(
                    f"{API_BASE}/auth/login",
                    data={"username": user["email"], "password": user["password"]}
                )
                if login_response.status_code != 200:
                    results.append(f"User {user_num}: Login failed")
                    return
                
                token = login_response.json()["access_token"]
                headers = {"Authorization": f"Bearer {token}"}
                
                # Create watch
                watch_data = {
                    "name": f"Watch {user_num}",
                    "url": "https://example.com/product",
                    "desired_price": 100.0,
                    "notify_email": user["email"]
                }
                watch_response = requests.post(f"{API_BASE}/watch", json=watch_data, headers=headers)
                if watch_response.status_code != 200:
                    results.append(f"User {user_num}: Create watch failed")
                    return
                
                # List watches
                list_response = requests.get(f"{API_BASE}/watch", headers=headers)
                if list_response.status_code != 200:
                    results.append(f"User {user_num}: List watches failed")
                    return
                
                watches = list_response.json()
                if len(watches) != 1:
                    results.append(f"User {user_num}: Wrong number of watches")
                    return
                
                results.append(f"User {user_num}: Success")
                
            except Exception as e:
                results.append(f"User {user_num}: Error - {e}")
        
        # Start multiple threads
        threads = []
        for i in range(3):
            thread = threading.Thread(target=user_workflow, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # All operations should succeed
        success_count = sum(1 for result in results if "Success" in result)
        assert success_count == 3, f"Expected 3 successes, got {success_count}. Results: {results}"
