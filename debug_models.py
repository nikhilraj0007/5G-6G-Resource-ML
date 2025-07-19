#!/usr/bin/env python3
"""
Debug script to understand what the ITU models are predicting
"""

import joblib
import numpy as np
from pathlib import Path

def debug_itu_models():
    """Debug the ITU models to understand their predictions."""
    print("🔍 Debugging ITU Models")
    print("=" * 50)
    
    # Load models
    models_dir = Path("models")
    data_dir = Path("data")
    
    # Load ensemble model
    try:
        ensemble_model = joblib.load(models_dir / "ensemble_fine_tuned.pkl")
        print("✅ Loaded ensemble model")
    except Exception as e:
        print(f"❌ Could not load ensemble model: {e}")
        return
    
    # Load scaler
    try:
        scaler = joblib.load(data_dir / "scaler.pkl")
        print("✅ Loaded scaler")
    except Exception as e:
        print(f"❌ Could not load scaler: {e}")
        return
    
    # Test different input features
    test_cases = [
        {
            "name": "High Signal, Low Latency, High Demand",
            "features": [90, 10, 150, 100],
            "expected": "Should give higher allocation"
        },
        {
            "name": "Low Signal, High Latency, Low Demand", 
            "features": [30, 40, 50, 60],
            "expected": "Should give lower allocation"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n🎯 Testing: {test_case['name']}")
        print(f"   Input features: {test_case['features']}")
        
        # Convert to 5G features (same as backend)
        signal_strength = test_case['features'][0]
        latency = test_case['features'][1]
        data_demand = test_case['features'][2]
        current_bandwidth = test_case['features'][3]
        
        # Convert signal strength to RSRP, RSRQ, SINR
        rsrp = -140 + (signal_strength / 100) * 96
        rsrq = -20 + (signal_strength / 100) * 17
        sinr = -10 + (signal_strength / 100) * 40
        throughput = current_bandwidth
        
        # Create feature array for model
        feature_names = ['rsrp', 'rsrq', 'sinr', 'throughput', 'latency', 'data_demand', 'current_bandwidth']
        X = np.array([[rsrp, rsrq, sinr, throughput, latency, data_demand, current_bandwidth]])
        
        print(f"   Converted 5G features:")
        for i, name in enumerate(feature_names):
            print(f"     {name}: {X[0][i]:.2f}")
        
        # Scale features
        X_scaled = scaler.transform(X)
        print(f"   Scaled features: {X_scaled[0]}")
        
        # Make prediction
        try:
            raw_prediction = ensemble_model.predict(X_scaled)[0]
            print(f"   Raw model prediction: {raw_prediction:.6f}")
            
            # Calculate bandwidth allocation
            if raw_prediction > 0:
                bandwidth_allocation = raw_prediction * data_demand
            else:
                signal_quality = (rsrp + 140) / 96
                latency_factor = max(0.1, 1 - (latency / 100))
                efficiency = signal_quality * latency_factor
                bandwidth_allocation = efficiency * data_demand
            
            bandwidth_allocation = max(10, min(200, bandwidth_allocation))
            print(f"   Final bandwidth allocation: {bandwidth_allocation:.2f} Mbps")
            
        except Exception as e:
            print(f"   ❌ Prediction error: {e}")

if __name__ == "__main__":
    debug_itu_models() 