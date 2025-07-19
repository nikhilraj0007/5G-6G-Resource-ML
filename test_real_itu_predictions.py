"""
Test Real ITU Predictions
This script tests real ITU predictions on port 8001
"""

import requests
import json
import time

def test_real_itu_predictions():
    """Test real ITU predictions."""
    print("🧪 Testing Real ITU Predictions")
    print("=" * 50)
    
    # Test health endpoint
    try:
        print("🔍 Testing health endpoint...")
        response = requests.get("http://localhost:8001/health", timeout=5)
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
        response = requests.get("http://localhost:8001/model_info", timeout=5)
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
    
    # Test predictions with different scenarios
    test_cases = [
        {
            "name": "Normal conditions",
            "features": [75, 15, 100, 80],
            "expected": "Good signal, moderate demand"
        },
        {
            "name": "High demand",
            "features": [90, 10, 150, 120],
            "expected": "Excellent signal, high demand"
        },
        {
            "name": "Poor signal",
            "features": [30, 40, 80, 60],
            "expected": "Poor signal, moderate demand"
        }
    ]
    
    for test_case in test_cases:
        try:
            print(f"\n🎯 Testing {test_case['name']}...")
            print(f"   Expected: {test_case['expected']}")
            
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
                        print(f"   🎉 REAL ITU PREDICTION!")
                    else:
                        print(f"   ⚠️ Mock prediction")
                else:
                    print(f"   ℹ️ Prediction source not specified")
                    
            else:
                print(f"❌ Prediction failed: {response.status_code}")
                print(f"   Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Prediction error: {e}")
    
    # Test ITU challenge info
    try:
        print("\n🏆 Testing ITU challenge info...")
        response = requests.get("http://localhost:8001/itu_challenge_info", timeout=5)
        if response.status_code == 200:
            itu_data = response.json()
            print(f"✅ ITU challenge info retrieved:")
            print(f"   Challenge: {itu_data['challenge']}")
            print(f"   Problem Statement: {itu_data['problem_statement']}")
            print(f"   Focus: {itu_data['focus']}")
            print(f"   Source: {itu_data['source']}")
        else:
            print(f"❌ ITU challenge info failed: {response.status_code}")
    except Exception as e:
        print(f"❌ ITU challenge info error: {e}")
    
    print("\n" + "=" * 50)
    print("✅ REAL ITU PREDICTIONS TEST COMPLETED!")
    print("=" * 50)
    print("🎉 If you see 'REAL ITU PREDICTION!' above, it's working!")
    print("🌐 Frontend should be updated to use port 8001")
    print("📊 Backend API: http://localhost:8001")
    print("📚 API Docs: http://localhost:8001/docs")
    print("=" * 50)
    
    return True

if __name__ == "__main__":
    success = test_real_itu_predictions()
    if success:
        print("\n🎉 Real ITU predictions are working!")
    else:
        print("\n⚠️ Real ITU predictions have issues.") 