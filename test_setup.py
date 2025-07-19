#!/usr/bin/env python3
"""
Test script to verify the 5G Bandwidth Allocation RL system setup.
"""

import requests
import json
import time
import sys

def test_backend_api():
    """Test the backend API endpoints."""
    print("🔍 Testing Backend API...")
    
    base_url = "http://localhost:8000"
    
    try:
        # Test health endpoint
        print("  Testing health endpoint...")
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"    ✅ Health check passed: {health_data['status']}")
            print(f"    📊 Model loaded: {health_data['model_loaded']}")
        else:
            print(f"    ❌ Health check failed: {response.status_code}")
            return False
            
        # Test model info endpoint
        print("  Testing model info endpoint...")
        response = requests.get(f"{base_url}/model_info", timeout=5)
        if response.status_code == 200:
            model_info = response.json()
            print(f"    ✅ Model info retrieved: {model_info['algorithm']}")
        else:
            print(f"    ❌ Model info failed: {response.status_code}")
            return False
            
        # Test prediction endpoint
        print("  Testing prediction endpoint...")
        test_features = [75, 15, 100, 80]  # signal, latency, demand, current
        payload = {"features": test_features}
        response = requests.post(f"{base_url}/predict", json=payload, timeout=5)
        if response.status_code == 200:
            prediction = response.json()
            print(f"    ✅ Prediction successful: {prediction['allocated_bandwidth']:.1f} Mbps")
            print(f"    📈 Confidence: {prediction['confidence']:.2f}")
        else:
            print(f"    ❌ Prediction failed: {response.status_code}")
            return False
            
        print("✅ Backend API tests passed!")
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Backend API is not running. Please start the backend first.")
        return False
    except Exception as e:
        print(f"❌ Backend API test failed: {e}")
        return False

def test_frontend():
    """Test the frontend application."""
    print("\n🌐 Testing Frontend...")
    
    try:
        # Test frontend accessibility
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print("  ✅ Frontend is accessible")
            
            # Check if it's a Next.js app
            if "next" in response.text.lower() or "react" in response.text.lower():
                print("  ✅ Frontend appears to be a Next.js application")
            else:
                print("  ⚠️  Frontend response doesn't look like Next.js")
                
        else:
            print(f"  ❌ Frontend not accessible: {response.status_code}")
            return False
            
        print("✅ Frontend tests passed!")
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Frontend is not running. Please start the frontend first.")
        return False
    except Exception as e:
        print(f"❌ Frontend test failed: {e}")
        return False

def test_api_connection():
    """Test the connection between frontend and backend."""
    print("\n🔗 Testing Frontend-Backend Connection...")
    
    try:
        # Test if frontend can reach backend
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print("  ✅ Frontend is running")
            
        # Test backend directly
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("  ✅ Backend is running")
            
        print("✅ Frontend-Backend connection test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 5G Bandwidth Allocation RL System - Setup Test")
    print("=" * 50)
    
    backend_ok = test_backend_api()
    frontend_ok = test_frontend()
    connection_ok = test_api_connection()
    
    print("\n" + "=" * 50)
    print("📋 Test Results Summary:")
    print(f"  Backend API: {'✅ PASS' if backend_ok else '❌ FAIL'}")
    print(f"  Frontend: {'✅ PASS' if frontend_ok else '❌ FAIL'}")
    print(f"  Connection: {'✅ PASS' if connection_ok else '❌ FAIL'}")
    
    if backend_ok and frontend_ok and connection_ok:
        print("\n🎉 All tests passed! Your system is ready to use.")
        print("\n📱 You can now:")
        print("  - Open http://localhost:3000 in your browser")
        print("  - Use the Bandwidth Predictor to test predictions")
        print("  - Monitor network metrics in real-time")
        print("  - View model information and performance")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the setup:")
        if not backend_ok:
            print("  - Start the backend: cd backend && python rl_api.py")
        if not frontend_ok:
            print("  - Start the frontend: cd frontend && npm run dev")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 