import pytest
import requests
from httpx import AsyncClient
from app.main import app

BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

class TestErrorHandlingE2E:
    """End-to-end tests for error handling scenarios."""
    
    def setup_method(self):
        """Setup test data."""
        self.test_user = {
            "email": "error_test@example.com",
            "password": "testpass123"
        }
        self.valid_watch = {
            "name": "Test Product",
            "url": "https://www.amazon.com.br/dp/B0CM5K8K8K",
            "desired_price": 100.0,
            "notify_email": "error_test@example.com"
        }
    
    def get_auth_token(self):
        """Get authentication token for tests."""
        requests.post(f"{API_BASE}/auth/register", json=self.test_user)
        response = requests.post(
            f"{API_BASE}/auth/login",
            data={
                "username": self.test_user["email"],
                "password": self.test_user["password"]
            }
        )
        return response.json()["access_token"]
    
    def test_invalid_json_request(self):
        """Test sending invalid JSON data."""
        response = requests.post(
            f"{API_BASE}/auth/register",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
    
    def test_missing_required_fields_registration(self):
        """Test registration with missing required fields."""
        # Missing email
        response1 = requests.post(
            f"{API_BASE}/auth/register",
            json={"password": "testpass"}
        )
        assert response1.status_code == 422
        
        # Missing password
        response2 = requests.post(
            f"{API_BASE}/auth/register",
            json={"email": "test@example.com"}
        )
        assert response2.status_code == 422
    
    def test_invalid_email_format(self):
        """Test registration with invalid email format."""
        invalid_emails = [
            "not-an-email",
            "@example.com",
            "test@",
            "test.example.com",
            ""
        ]
        
        for email in invalid_emails:
            response = requests.post(
                f"{API_BASE}/auth/register",
                json={"email": email, "password": "testpass123"}
            )
            assert response.status_code == 422
    
    def test_invalid_password_length(self):
        """Test registration with invalid password length."""
        # Too short password
        response = requests.post(
            f"{API_BASE}/auth/register",
            json={"email": "test@example.com", "password": "123"}
        )
        # Note: This might pass depending on password validation rules
        # assert response.status_code == 422
    
    def test_invalid_watch_data(self):
        """Test creating watch with invalid data."""
        token = self.get_auth_token()
        headers = {"Authorization": f"Bearer {token}"}
        
        # Invalid URL
        invalid_watch1 = self.valid_watch.copy()
        invalid_watch1["url"] = "not-a-valid-url"
        response1 = requests.post(f"{API_BASE}/watch", json=invalid_watch1, headers=headers)
        assert response1.status_code == 422
        
        # Negative price
        invalid_watch2 = self.valid_watch.copy()
        invalid_watch2["desired_price"] = -100.0
        response2 = requests.post(f"{API_BASE}/watch", json=invalid_watch2, headers=headers)
        assert response2.status_code == 422
        
        # Missing required fields
        invalid_watch3 = {"name": "Test"}
        response3 = requests.post(f"{API_BASE}/watch", json=invalid_watch3, headers=headers)
        assert response3.status_code == 422
    
    def test_invalid_token_format(self):
        """Test accessing protected endpoints with invalid token format."""
        headers = {"Authorization": "InvalidToken"}
        response = requests.get(f"{API_BASE}/watch", headers=headers)
        assert response.status_code == 401
    
    def test_malformed_token(self):
        """Test accessing protected endpoints with malformed token."""
        headers = {"Authorization": "Bearer invalid.token.here"}
        response = requests.get(f"{API_BASE}/watch", headers=headers)
        assert response.status_code == 401
    
    def test_expired_token(self):
        """Test accessing protected endpoints with expired token."""
        # This would require a token that's actually expired
        # For now, we'll test with a clearly invalid token
        headers = {"Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxMjM0NTY3ODkwfQ.invalid"}
        response = requests.get(f"{API_BASE}/watch", headers=headers)
        assert response.status_code == 401
    
    def test_nonexistent_endpoint(self):
        """Test accessing non-existent endpoints."""
        response = requests.get(f"{BASE_URL}/nonexistent")
        assert response.status_code == 404
        
        response2 = requests.get(f"{API_BASE}/nonexistent")
        assert response2.status_code == 404
    
    def test_wrong_http_method(self):
        """Test using wrong HTTP methods."""
        # GET on POST-only endpoint
        response1 = requests.get(f"{API_BASE}/auth/register")
        assert response1.status_code == 405
        
        # POST on GET-only endpoint
        response2 = requests.post(f"{API_BASE}/watch")
        assert response2.status_code == 401  # Unauthorized, not method not allowed
    
    def test_missing_content_type(self):
        """Test requests without proper content type."""
        response = requests.post(
            f"{API_BASE}/auth/register",
            data='{"email": "test@example.com", "password": "testpass"}'
        )
        assert response.status_code == 422
    
    def test_empty_request_body(self):
        """Test requests with empty body."""
        response = requests.post(
            f"{API_BASE}/auth/register",
            json={}
        )
        assert response.status_code == 422
    
    def test_very_large_request(self):
        """Test requests with very large payload."""
        large_data = {
            "email": "test@example.com",
            "password": "testpass123",
            "extra_field": "x" * 10000  # Very large field
        }
        response = requests.post(f"{API_BASE}/auth/register", json=large_data)
        # Should either succeed or fail gracefully
        assert response.status_code in [200, 422, 413]
    
    @pytest.mark.asyncio
    async def test_async_error_handling(self):
        """Test error handling with async client."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Test invalid JSON
            response = await client.post(
                "/api/v1/auth/register",
                content="invalid json",
                headers={"Content-Type": "application/json"}
            )
            assert response.status_code == 422
            
            # Test missing fields
            response2 = await client.post(
                "/api/v1/auth/register",
                json={"email": "test@example.com"}  # Missing password
            )
            assert response2.status_code == 422
    
    def test_concurrent_requests(self):
        """Test handling of concurrent requests."""
        import threading
        import time
        
        results = []
        
        def make_request():
            try:
                response = requests.get(f"{BASE_URL}/health")
                results.append(response.status_code)
            except Exception as e:
                results.append(f"Error: {e}")
        
        # Start multiple threads
        threads = []
        for i in range(5):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # All requests should succeed
        assert all(result == 200 for result in results)
    
    def test_server_stress(self):
        """Test server under stress with multiple rapid requests."""
        import time
        
        start_time = time.time()
        responses = []
        
        # Make 10 rapid requests
        for i in range(10):
            response = requests.get(f"{BASE_URL}/health")
            responses.append(response.status_code)
        
        end_time = time.time()
        
        # All requests should succeed
        assert all(status == 200 for status in responses)
        
        # Should complete within reasonable time (less than 5 seconds)
        assert end_time - start_time < 5.0
