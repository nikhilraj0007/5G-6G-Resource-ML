#!/usr/bin/env python3
"""
Test script to verify that predictions change with different input values
"""

import requests
import json
import time

def test_dynamic_predictions():
    """Test that predictions change with different inputs."""
    print("🧪 Testing Dynamic Predictions")
    print("=" * 50)
    
    # Test cases with different input values
    test_cases = [
        {
            "name": "High Signal, Low Latency, High Demand",
            "features": [90, 10, 150, 100],
            "expected_change": "Should give higher allocation"
        },
        {
            "name": "Low Signal, High Latency, Low Demand", 
            "features": [30, 40, 50, 60],
            "expected_change": "Should give lower allocation"
        },
        {
            "name": "Medium Signal, Medium Latency, Medium Demand",
            "features": [60, 25, 100, 80],
            "expected_change": "Should give medium allocation"
        },
        {
            "name": "Very High Signal, Very Low Latency, Very High Demand",
            "features": [95, 5, 200, 150],
            "expected_change": "Should give very high allocation"
        }
    ]
    
    predictions = []
    
    for i, test_case in enumerate(test_cases):
        try:
            print(f"\n🎯 Test {i+1}: {test_case['name']}")
            print(f"   Input: Signal={test_case['features'][0]}, Latency={test_case['features'][1]}, Demand={test_case['features'][2]}, Current={test_case['features'][3]}")
            
            prediction_request = {
                "features": test_case['features'],
                "model_type": "ensemble"
            }
            
            response = requests.post(
                "http://localhost:8002/predict",
                json=prediction_request,
                timeout=10
            )
            
            if response.status_code == 200:
                prediction_data = response.json()
                prediction = prediction_data['prediction']
                predictions.append(prediction)
                
                print(f"   ✅ Prediction: {prediction:.2f} Mbps")
                print(f"   📊 Model: {prediction_data['model_used']}")
                print(f"   ⏱️ Processing: {prediction_data['processing_time_ms']:.2f}ms")
                
                if 'prediction_source' in prediction_data and prediction_data['prediction_source'] == 'real':
                    print(f"   🎉 REAL ITU PREDICTION!")
                else:
                    print(f"   ⚠️ Mock prediction")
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
    success = test_dynamic_predictions()
    if success:
        print("\n🎉 SUCCESS: Dynamic predictions are working!")
    else:
        print("\n❌ FAILED: Predictions are not changing with inputs") 