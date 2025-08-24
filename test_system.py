#!/usr/bin/env python3
"""
Simple test script to verify SCE Log Analysis System functionality
"""

import requests
import json
import time

def test_backend_health():
    """Test backend health endpoint"""
    try:
        response = requests.get("http://localhost:5000/health", timeout=10)
        if response.status_code == 200:
            print("✅ Backend health check passed")
            return True
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend health check error: {str(e)}")
        return False

def test_log_analysis():
    """Test log analysis endpoint"""
    try:
        test_log = "2024-01-15 14:23:45 ERROR TRANSFORMER_T1 Temperature warning: 115.2 °C at transformer"

        data = {
            "log_content": test_log,
            "llm_service": "azure"
        }

        response = requests.post("http://localhost:5000/analyze", json=data, timeout=30)

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✅ Log analysis test passed")
                print(f"   Analysis preview: {result.get('analysis', '')[:100]}...")
                return True
            else:
                print(f"❌ Log analysis failed: {result.get('error')}")
                return False
        else:
            print(f"❌ Log analysis request failed: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ Log analysis test error: {str(e)}")
        return False

def test_metrics():
    """Test metrics endpoint"""
    try:
        response = requests.get("http://localhost:5000/metrics", timeout=10)
        if response.status_code == 200:
            print("✅ Metrics endpoint test passed")
            return True
        else:
            print(f"❌ Metrics test failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Metrics test error: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🧪 Running SCE Log Analysis System Tests...")
    print("=" * 50)

    tests = [
        ("Backend Health", test_backend_health),
        ("Log Analysis", test_log_analysis),
        ("Metrics", test_metrics)
    ]

    results = []

    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        result = test_func()
        results.append((test_name, result))

        if not result:
            print(f"⏸️  Skipping remaining tests due to {test_name} failure")
            break

        time.sleep(1)  # Small delay between tests

    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name}: {status}")

    print(f"\n🎯 Overall: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! System is ready for use.")
        return True
    else:
        print("⚠️  Some tests failed. Check system configuration.")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
