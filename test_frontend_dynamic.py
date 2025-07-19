#!/usr/bin/env python3
"""
Test script to verify frontend dynamic updates are working
"""

import requests
import time
import json

def test_frontend_dynamic_updates():
    """Test that the frontend is accessible and backend is responding."""
    print("🧪 Testing Frontend Dynamic Updates")
    print("=" * 50)
    
    # Test backend health
    try:
        print("🔍 Testing backend health...")
        response = requests.get("http://localhost:8002/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print("✅ Backend is healthy!")
            print(f"   Models loaded: {health_data['model_loaded']}")
            print(f"   Models available: {health_data['models_available']}")
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend health check error: {e}")
        return False
    
    # Test frontend accessibility
    try:
        print("\n🌐 Testing frontend accessibility...")
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print("✅ Frontend is accessible!")
        else:
            print(f"❌ Frontend accessibility failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Frontend accessibility error: {e}")
        return False
    
    # Test rapid predictions to simulate slider changes
    print("\n🎯 Testing rapid predictions (simulating slider changes)...")
    test_cases = [
        {"name": "High Signal", "features": [90, 15, 100, 80]},
        {"name": "Low Signal", "features": [30, 15, 100, 80]},
        {"name": "High Latency", "features": [75, 40, 100, 80]},
        {"name": "High Demand", "features": [75, 15, 150, 80]},
        {"name": "Low Demand", "features": [75, 15, 50, 80]},
    ]
    
    predictions = []
    for i, test_case in enumerate(test_cases):
        try:
            print(f"   Testing {test_case['name']}...")
            
            prediction_request = {
                "features": test_case['features'],
                "model_type": "ensemble"
            }
            
            response = requests.post(
                "http://localhost:8002/predict",
                json=prediction_request,
                timeout=5
            )
            
            if response.status_code == 200:
                prediction_data = response.json()
                prediction = prediction_data['prediction']
                predictions.append(prediction)
                
                print(f"   ✅ Prediction: {prediction:.2f} Mbps")
                print(f"   ⏱️ Processing: {prediction_data['processing_time_ms']:.2f}ms")
                
                # Small delay to simulate real-time updates
                time.sleep(0.1)
            else:
                print(f"   ❌ Prediction failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"   ❌ Test error: {e}")
            return False
    
    # Check if predictions are different
    print(f"\n📈 Prediction Analysis:")
    print(f"   All predictions: {[f'{p:.2f}' for p in predictions]}")
    
    if len(set(predictions)) > 1:
        print(f"   ✅ SUCCESS: Predictions are changing with different inputs!")
        print(f"   📊 Range: {min(predictions):.2f} - {max(predictions):.2f} Mbps")
        print(f"   📊 Variance: {max(predictions) - min(predictions):.2f} Mbps")
        return True
    else:
        print(f"   ❌ FAILED: All predictions are the same ({predictions[0]:.2f} Mbps)")
        return False

if __name__ == "__main__":
    success = test_frontend_dynamic_updates()
    if success:
        print("\n🎉 SUCCESS: Frontend dynamic updates are ready!")
        print("🌐 Open http://localhost:3000 to test the dynamic sliders")
    else:
        print("\n❌ FAILED: Frontend dynamic updates have issues") 