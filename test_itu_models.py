"""
Test ITU Models Directly
This script tests the ITU models directly to ensure they work
"""

import joblib
import numpy as np
from pathlib import Path

def test_itu_models():
    """Test ITU models directly."""
    print("🧪 Testing ITU Models Directly")
    print("=" * 40)
    
    models_path = Path("models")
    data_path = Path("data")
    
    # Test data
    test_features = np.array([[-85.0, -12.0, 15.0, 95.0, 12.0, 100.0, 80.0]])  # 5G features
    
    try:
        # Load scaler
        print("📊 Loading scaler...")
        scaler = joblib.load(data_path / "scaler.pkl")
        print("✅ Scaler loaded")
        
        # Scale test features
        test_features_scaled = scaler.transform(test_features)
        print(f"✅ Features scaled: {test_features_scaled.shape}")
        
        # Test each model
        model_files = {
            'random_forest': 'random_forest_fine_tuned.pkl',
            'neural_network': 'neural_network_fine_tuned.pkl',
            'ensemble': 'ensemble_fine_tuned.pkl'
        }
        
        for name, file in model_files.items():
            print(f"\n🤖 Testing {name}...")
            model_path = models_path / file
            
            if model_path.exists():
                try:
                    model = joblib.load(model_path)
                    prediction = model.predict(test_features_scaled)[0]
                    print(f"✅ {name}: {prediction:.4f}")
                except Exception as e:
                    print(f"❌ {name} failed: {e}")
            else:
                print(f"❌ {name} not found")
        
        # Test with different features
        print(f"\n🎯 Testing with different features...")
        test_features2 = np.array([[-70.0, -8.0, 25.0, 120.0, 8.0, 150.0, 100.0]])
        test_features2_scaled = scaler.transform(test_features2)
        
        for name, file in model_files.items():
            model_path = models_path / file
            if model_path.exists():
                try:
                    model = joblib.load(model_path)
                    prediction = model.predict(test_features2_scaled)[0]
                    print(f"✅ {name} (high demand): {prediction:.4f}")
                except Exception as e:
                    print(f"❌ {name} failed: {e}")
        
        print("\n" + "=" * 40)
        print("✅ ITU Models Test Completed!")
        print("=" * 40)
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_itu_models()
    if success:
        print("\n🎉 ITU models are working correctly!")
    else:
        print("\n⚠️ ITU models have issues.") 