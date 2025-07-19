#!/usr/bin/env python3
"""
Quick test script to verify ITU predictions are working
"""

import requests
import json
import time

def test_itu_predictions():
    """Test ITU predictions."""
    print("🧪 Quick Test: ITU Predictions")
    print("=" * 50)
    
    # Test health endpoint
    try:
        print("🔍 Testing health endpoint...")
        response = requests.get("http://localhost:8002/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print("✅ Backend is running!")
            print(f"   Model loaded: {health_data['model_loaded']}")
            print(f"   Models available: {health_data['models_available']}")
            print(f"   ITU Challenge: {health_data['itu_challenge']}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Could not connect to backend: {e}")
        return False
    
    # Test prediction
    try:
        print("\n🎯 Testing prediction...")
        prediction_request = {
            "features": [75, 15, 100, 80],
            "model_type": "ensemble"
        }
        
        response = requests.post(
            "http://localhost:8002/predict",
            json=prediction_request,
            timeout=10
        )
        
        if response.status_code == 200:
            prediction_data = response.json()
            print("✅ Prediction successful!")
            print(f"   Prediction: {prediction_data['prediction']:.2f} Mbps")
            print(f"   Confidence: {prediction_data['confidence']:.4f}")
            print(f"   Model used: {prediction_data['model_used']}")
            print(f"   Processing time: {prediction_data['processing_time_ms']:.2f}ms")
            
            # Check if it's real or mock prediction
            if 'prediction_source' in prediction_data:
                if prediction_data['prediction_source'] == 'real':
                    print("   🎉 REAL ITU PREDICTION!")
                    return True
                else:
                    print("   ⚠️ Still using mock prediction")
                    return False
            else:
                print("   ℹ️ Prediction source not specified")
                return False
        else:
            print(f"❌ Prediction failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Prediction error: {e}")
        return False

if __name__ == "__main__":
    success = test_itu_predictions()
    if success:
        print("\n🎉 SUCCESS: ITU predictions are working!")
    else:
        print("\n❌ FAILED: ITU predictions are not working") 