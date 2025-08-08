#!/usr/bin/env python3
"""
E2E Test Runner for PriceRadar
Run this script to execute all end-to-end tests
"""

import subprocess
import sys
import time
import requests
from pathlib import Path

def check_server_running():
    """Check if the server is running on localhost:8000."""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def start_server():
    """Start the server in background."""
    print("🚀 Starting PriceRadar server...")
    try:
        # Start server in background
        process = subprocess.Popen([
            "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Wait for server to start
        for i in range(30):  # Wait up to 30 seconds
            if check_server_running():
                print("✅ Server is running on http://localhost:8000")
                return process
            time.sleep(1)
        
        print("❌ Server failed to start within 30 seconds")
        return None
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return None

def run_tests():
    """Run all E2E tests."""
    print("🧪 Running E2E tests...")
    
    # Test files to run
    test_files = [
        "tests/test_e2e_health.py",
        "tests/test_e2e_auth.py", 
        "tests/test_e2e_watch.py",
        "tests/test_e2e_error_handling.py",
        "tests/test_e2e_integration.py"
    ]
    
    results = {}
    
    for test_file in test_files:
        if Path(test_file).exists():
            print(f"\n📋 Running {test_file}...")
            try:
                result = subprocess.run([
                    "python", "-m", "pytest", test_file, "-v", "--tb=short"
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    print(f"✅ {test_file} - PASSED")
                    results[test_file] = "PASSED"
                else:
                    print(f"❌ {test_file} - FAILED")
                    print(f"Error: {result.stderr}")
                    results[test_file] = "FAILED"
                    
            except Exception as e:
                print(f"❌ {test_file} - ERROR: {e}")
                results[test_file] = "ERROR"
        else:
            print(f"⚠️  {test_file} - NOT FOUND")
            results[test_file] = "NOT FOUND"
    
    return results

def print_summary(results):
    """Print test results summary."""
    print("\n" + "="*60)
    print("📊 E2E Test Results Summary")
    print("="*60)
    
    passed = sum(1 for status in results.values() if status == "PASSED")
    failed = sum(1 for status in results.values() if status == "FAILED")
    errors = sum(1 for status in results.values() if status == "ERROR")
    not_found = sum(1 for status in results.values() if status == "NOT FOUND")
    
    for test_file, status in results.items():
        status_icon = "✅" if status == "PASSED" else "❌" if status == "FAILED" else "⚠️"
        print(f"{status_icon} {test_file}: {status}")
    
    print(f"\n📈 Summary:")
    print(f"   ✅ Passed: {passed}")
    print(f"   ❌ Failed: {failed}")
    print(f"   ⚠️  Errors: {errors}")
    print(f"   🔍 Not Found: {not_found}")
    print(f"   📊 Total: {len(results)}")
    
    if failed == 0 and errors == 0:
        print("\n🎉 All E2E tests passed!")
        return True
    else:
        print(f"\n💥 {failed + errors} test(s) failed!")
        return False

def main():
    """Main test runner."""
    print("🧪 PriceRadar E2E Test Runner")
    print("="*40)
    
    # Check if server is already running
    if check_server_running():
        print("✅ Server is already running")
        server_process = None
    else:
        # Start server
        server_process = start_server()
        if server_process is None:
            print("❌ Cannot start server. Make sure you're in the project directory and virtual environment is activated.")
            return False
    
    try:
        # Run tests
        results = run_tests()
        
        # Print summary
        success = print_summary(results)
        
        return success
        
    finally:
        # Clean up server process
        if server_process:
            print("\n🛑 Stopping server...")
            server_process.terminate()
            server_process.wait()

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
