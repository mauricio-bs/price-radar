#!/usr/bin/env python3
"""
Demo E2E Tests for PriceRadar
This script demonstrates how to manually test the API endpoints
"""

import requests
import json
import time
from typing import Optional

BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

class PriceRadarE2EDemo:
    """Demo class for E2E testing."""
    
    def __init__(self):
        self.test_user = {
            "email": "demo_test@example.com",
            "password": "demo123"
        }
        self.token = None
    
    def print_step(self, step: str, description: str):
        """Print a test step."""
        print(f"\n{'='*60}")
        print(f"🔍 STEP {step}: {description}")
        print(f"{'='*60}")
    
    def print_response(self, response: requests.Response, title: str):
        """Print response details."""
        print(f"\n📋 {title}")
        print(f"Status: {response.status_code}")
        try:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
        except:
            print(f"Response: {response.text}")
    
    def check_server(self) -> bool:
        """Check if server is running."""
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=5)
            if response.status_code == 200:
                print("✅ Server is running")
                return True
            else:
                print("❌ Server responded with error")
                return False
        except requests.exceptions.ConnectionError:
            print("❌ Server is not running")
            print("Please start the server with: uvicorn app.main:app --reload")
            return False
    
    def test_health_endpoint(self):
        """Test health endpoint."""
        self.print_step("1", "Testing Health Endpoint")
        
        if not self.check_server():
            return False
        
        response = requests.get(f"{BASE_URL}/health")
        self.print_response(response, "Health Check")
        
        if response.status_code == 200:
            data = response.json()
            assert data["status"] == "healthy"
            print("✅ Health endpoint working correctly")
            return True
        else:
            print("❌ Health endpoint failed")
            return False
    
    def test_user_registration(self):
        """Test user registration."""
        self.print_step("2", "Testing User Registration")
        
        response = requests.post(f"{API_BASE}/auth/register", json=self.test_user)
        self.print_response(response, "User Registration")
        
        if response.status_code == 200:
            data = response.json()
            assert data["email"] == self.test_user["email"]
            assert "id" in data
            print("✅ User registration successful")
            return True
        else:
            print("❌ User registration failed")
            return False
    
    def test_user_login(self):
        """Test user login."""
        self.print_step("3", "Testing User Login")
        
        response = requests.post(
            f"{API_BASE}/auth/login",
            data={
                "username": self.test_user["email"],
                "password": self.test_user["password"]
            }
        )
        self.print_response(response, "User Login")
        
        if response.status_code == 200:
            data = response.json()
            assert "access_token" in data
            assert data["token_type"] == "bearer"
            self.token = data["access_token"]
            print("✅ User login successful")
            return True
        else:
            print("❌ User login failed")
            return False
    
    def test_create_watch(self):
        """Test creating a price watch."""
        self.print_step("4", "Testing Watch Creation")
        
        if not self.token:
            print("❌ No authentication token available")
            return False
        
        watch_data = {
            "name": "iPhone 15 Demo",
            "url": "https://www.amazon.com.br/dp/B0CM5K8K8K",
            "desired_price": 5000.0,
            "notify_email": "demo_test@example.com",
            "css_selector": ".a-price-whole"
        }
        
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.post(f"{API_BASE}/watch", json=watch_data, headers=headers)
        self.print_response(response, "Create Watch")
        
        if response.status_code == 200:
            data = response.json()
            assert data["name"] == watch_data["name"]
            assert data["url"] == watch_data["url"]
            print("✅ Watch creation successful")
            return True
        else:
            print("❌ Watch creation failed")
            return False
    
    def test_list_watches(self):
        """Test listing watches."""
        self.print_step("5", "Testing Watch Listing")
        
        if not self.token:
            print("❌ No authentication token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(f"{API_BASE}/watch", headers=headers)
        self.print_response(response, "List Watches")
        
        if response.status_code == 200:
            data = response.json()
            assert isinstance(data, list)
            print(f"✅ Found {len(data)} watches")
            return True
        else:
            print("❌ Watch listing failed")
            return False
    
    def test_unauthorized_access(self):
        """Test unauthorized access."""
        self.print_step("6", "Testing Unauthorized Access")
        
        response = requests.get(f"{API_BASE}/watch")
        self.print_response(response, "Unauthorized Access")
        
        if response.status_code == 403:
            print("✅ Unauthorized access properly blocked")
            return True
        else:
            print("❌ Unauthorized access not properly handled")
            return False
    
    def test_error_handling(self):
        """Test error handling."""
        self.print_step("7", "Testing Error Handling")
        
        # Test invalid registration data
        invalid_user = {"email": "invalid-email", "password": "123"}
        response = requests.post(f"{API_BASE}/auth/register", json=invalid_user)
        self.print_response(response, "Invalid Registration Data")
        
        if response.status_code == 422:
            print("✅ Invalid data properly rejected")
        else:
            print("❌ Invalid data not properly handled")
        
        # Test non-existent endpoint
        response = requests.get(f"{BASE_URL}/nonexistent")
        self.print_response(response, "Non-existent Endpoint")
        
        if response.status_code == 404:
            print("✅ Non-existent endpoint properly handled")
            return True
        else:
            print("❌ Non-existent endpoint not properly handled")
            return False
    
    def run_all_tests(self):
        """Run all E2E tests."""
        print("🧪 PriceRadar E2E Test Demo")
        print("="*50)
        
        tests = [
            ("Health Endpoint", self.test_health_endpoint),
            ("User Registration", self.test_user_registration),
            ("User Login", self.test_user_login),
            ("Create Watch", self.test_create_watch),
            ("List Watches", self.test_list_watches),
            ("Unauthorized Access", self.test_unauthorized_access),
            ("Error Handling", self.test_error_handling),
        ]
        
        results = []
        
        for test_name, test_func in tests:
            try:
                result = test_func()
                results.append((test_name, result))
            except Exception as e:
                print(f"❌ {test_name} failed with exception: {e}")
                results.append((test_name, False))
        
        # Print summary
        print(f"\n{'='*60}")
        print("📊 E2E Test Results Summary")
        print(f"{'='*60}")
        
        passed = sum(1 for _, result in results if result)
        failed = len(results) - passed
        
        for test_name, result in results:
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"{status}: {test_name}")
        
        print(f"\n📈 Summary: {passed}/{len(results)} tests passed")
        
        if passed == len(results):
            print("🎉 All E2E tests passed!")
        else:
            print(f"💥 {failed} test(s) failed!")
        
        return passed == len(results)

def main():
    """Main function."""
    demo = PriceRadarE2EDemo()
    success = demo.run_all_tests()
    
    if success:
        print("\n🚀 Ready for production!")
    else:
        print("\n🔧 Some tests failed - check the implementation")

if __name__ == "__main__":
    main()
