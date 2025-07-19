"""
Test Backend Directly
This script tests the backend directly to see why ITU models aren't loading
"""

import requests
import json
import time

def test_backend_direct():
    """Test backend directly."""
    print("🧪 Testing Backend Directly")
    print("=" * 40)
    
    # Test health endpoint
    try:
        print("🔍 Testing health endpoint...")
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ Health check passed:")
            print(f"   Status: {health_data['status']}")
            print(f"   Models loaded: {health_data['model_loaded']}")
            print(f"   Models available: {health_data['models_available']}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    
    # Test model info
    try:
        print("\n📊 Testing model info...")
        response = requests.get("http://localhost:8000/model_info", timeout=5)
        if response.status_code == 200:
            model_info = response.json()
            print(f"✅ Model info retrieved:")
            print(f"   Model: {model_info['model_name']}")
            print(f"   Type: {model_info['model_type']}")
            print(f"   Accuracy: {model_info['accuracy']}")
            print(f"   Features: {len(model_info['features'])}")
            print(f"   Source: {model_info['training_data']['source']}")
        else:
            print(f"❌ Model info failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Model info error: {e}")
    
    # Test prediction with different features
    test_cases = [
        {
            "name": "Normal conditions",
            "features": [75, 15, 100, 80]
        },
        {
            "name": "High demand",
            "features": [90, 10, 150, 120]
        },
        {
            "name": "Poor signal",
            "features": [30, 40, 80, 60]
        }
    ]
    
    for test_case in test_cases:
        try:
            print(f"\n🎯 Testing {test_case['name']}...")
            request_data = {
                "features": test_case['features'],
                "model_type": "ensemble"
            }
            
            response = requests.post(
                "http://localhost:8000/predict",
                json=request_data,
                timeout=10
            )
            
            if response.status_code == 200:
                prediction_data = response.json()
                print(f"✅ Prediction successful:")
                print(f"   Prediction: {prediction_data['prediction']:.2f} Mbps")
                print(f"   Confidence: {prediction_data['confidence']:.4f}")
                print(f"   Model used: {prediction_data['model_used']}")
                print(f"   Processing time: {prediction_data['processing_time_ms']:.2f}ms")
                print(f"   Features used: {prediction_data['features_used']}")
                
                if 'prediction_source' in prediction_data:
                    if prediction_data['prediction_source'] == 'real':
                        print(f"   🎉 REAL PREDICTION (ITU Dataset)!")
                    else:
                        print(f"   ⚠️ Mock prediction")
                else:
                    print(f"   ℹ️ Prediction source not specified")
            else:
                print(f"❌ Prediction failed: {response.status_code}")
                print(f"   Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Prediction error: {e}")
    
    print("\n" + "=" * 40)
    print("✅ BACKEND DIRECT TEST COMPLETED!")
    print("=" * 40)
    
    return True

if __name__ == "__main__":
    success = test_backend_direct()
    if success:
        print("\n🎉 Backend is working! Check the results above.")
    else:
        print("\n⚠️ Backend has issues.") 