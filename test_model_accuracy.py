#!/usr/bin/env python3
"""
Test script to check model accuracy and verify they're working correctly
"""

import joblib
import numpy as np
from pathlib import Path

def test_model_accuracy():
    """Test the model accuracy with actual training data."""
    print("🔍 Testing Model Accuracy")
    print("=" * 50)
    
    # Load models and data
    models_dir = Path("models")
    data_dir = Path("data")
    
    try:
        ensemble_model = joblib.load(models_dir / "ensemble_fine_tuned.pkl")
        scaler = joblib.load(data_dir / "scaler.pkl")
        X_test = np.load(data_dir / "X_test_itu.npy")
        y_test = np.load(data_dir / "y_test_reg_itu.npy")
        print("✅ Loaded models and test data")
    except Exception as e:
        print(f"❌ Could not load models/data: {e}")
        return
    
    print(f"📊 Test data shape: {X_test.shape}")
    print(f"📊 Test targets range: {y_test.min():.3f} to {y_test.max():.3f}")
    
    # Test with first 5 samples
    X_sample = X_test[:5]
    y_sample = y_test[:5]
    
    print(f"\n🎯 Testing with 5 sample inputs:")
    for i in range(5):
        print(f"\n   Sample {i+1}:")
        print(f"   Input features: {X_sample[i]}")
        print(f"   Expected target: {y_sample[i]:.3f}")
        
        # Scale and predict
        X_scaled = scaler.transform(X_sample[i:i+1])
        prediction = ensemble_model.predict(X_scaled)[0]
        print(f"   Model prediction: {prediction:.3f}")
        
        # Calculate error
        error = abs(prediction - y_sample[i])
        print(f"   Absolute error: {error:.3f}")
        
        # Check if prediction is reasonable
        if 0.5 <= prediction <= 2.0:
            print(f"   ✅ Prediction is reasonable")
        else:
            print(f"   ❌ Prediction is outside expected range (0.5-2.0)")

if __name__ == "__main__":
    test_model_accuracy() 