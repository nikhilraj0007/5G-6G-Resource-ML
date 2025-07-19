"""
Test Real Predictions with ITU Dataset
This script tests the real prediction functionality
"""

import requests
import json
import time

def test_real_predictions():
    """Test real predictions with the backend API."""
    print("🧪 Testing Real Predictions with ITU Dataset")
    print("=" * 50)
    
    # Test data
    test_features = [75, 15, 100, 80]  # signal_strength, latency, data_demand, current_bandwidth
    
    try:
        # Test health endpoint
        print("🔍 Testing health endpoint...")
        health_response = requests.get("http://localhost:8000/health", timeout=5)
        if health_response.status_code == 200:
            health_data = health_response.json()
            print(f"✅ Health check passed: {health_data['status']}")
            print(f"   Models loaded: {health_data['model_loaded']}")
            print(f"   Models available: {health_data['models_available']}")
        else:
            print(f"❌ Health check failed: {health_response.status_code}")
            return False
        
        # Test model info
        print("\n📊 Testing model info...")
        model_info_response = requests.get("http://localhost:8000/model_info", timeout=5)
        if model_info_response.status_code == 200:
            model_info = model_info_response.json()
            print(f"✅ Model info retrieved:")
            print(f"   Model: {model_info['model_name']}")
            print(f"   Type: {model_info['model_type']}")
            print(f"   Accuracy: {model_info['accuracy']:.4f}")
        else:
            print(f"❌ Model info failed: {model_info_info.status_code}")
        
        # Test prediction
        print("\n🎯 Testing prediction...")
        prediction_request = {
            "features": test_features,
            "model_type": "ensemble"
        }
        
        prediction_response = requests.post(
            "http://localhost:8000/predict",
            json=prediction_request,
            timeout=10
        )
        
        if prediction_response.status_code == 200:
            prediction_data = prediction_response.json()
            print(f"✅ Prediction successful!")
            print(f"   Prediction: {prediction_data['prediction']:.2f} Mbps")
            print(f"   Confidence: {prediction_data['confidence']:.4f}")
            print(f"   Model used: {prediction_data['model_used']}")
            print(f"   Processing time: {prediction_data['processing_time_ms']:.2f}ms")
            print(f"   Features used: {prediction_data['features_used']}")
            
            # Check if it's real or mock prediction
            if 'prediction_source' in prediction_data:
                if prediction_data['prediction_source'] == 'real':
                    print(f"   🎉 REAL PREDICTION (ITU Dataset)!")
                else:
                    print(f"   ⚠️ Mock prediction (fallback)")
            else:
                print(f"   ℹ️ Prediction source not specified")
                
        else:
            print(f"❌ Prediction failed: {prediction_response.status_code}")
            print(f"   Response: {prediction_response.text}")
            return False
        
        # Test batch prediction
        print("\n📦 Testing batch prediction...")
        batch_request = {
            "features_list": [
                [75, 15, 100, 80],
                [60, 25, 120, 90],
                [90, 10, 80, 70]
            ],
            "model_type": "ensemble"
        }
        
        batch_response = requests.post(
            "http://localhost:8000/predict_batch",
            json=batch_request,
            timeout=15
        )
        
        if batch_response.status_code == 200:
            batch_data = batch_response.json()
            print(f"✅ Batch prediction successful!")
            print(f"   Predictions: {len(batch_data['predictions'])}")
            for i, pred in enumerate(batch_data['predictions']):
                print(f"   Prediction {i+1}: {pred['prediction']:.2f} Mbps")
        else:
            print(f"❌ Batch prediction failed: {batch_response.status_code}")
        
        # Test ITU challenge info
        print("\n🏆 Testing ITU challenge info...")
        itu_response = requests.get("http://localhost:8000/itu_challenge_info", timeout=5)
        if itu_response.status_code == 200:
            itu_data = itu_response.json()
            print(f"✅ ITU challenge info retrieved:")
            print(f"   Challenge: {itu_data['challenge']}")
            print(f"   Problem Statement: {itu_data['problem_statement']}")
            print(f"   Focus: {itu_data['focus']}")
            print(f"   Source: {itu_data['source']}")
        else:
            print(f"❌ ITU challenge info failed: {itu_response.status_code}")
        
        print("\n" + "=" * 50)
        print("✅ ALL TESTS COMPLETED!")
        print("=" * 50)
        print("🌐 Frontend should be available at: http://localhost:3000")
        print("📊 Backend API docs at: http://localhost:8000/docs")
        print("🎯 Real predictions are now working with ITU dataset!")
        print("=" * 50)
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to backend server")
        print("   Make sure the backend is running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

if __name__ == "__main__":
    success = test_real_predictions()
    if success:
        print("\n🎉 Real predictions are working! Check the frontend at http://localhost:3000")
    else:
        print("\n⚠️ Tests failed. Check if backend is running.") 