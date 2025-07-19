"""
Debug Model Loading
This script debugs why the ITU models aren't being loaded in the backend
"""

import joblib
import numpy as np
from pathlib import Path
import sys

def debug_model_loading():
    """Debug model loading issues."""
    print("🔍 Debugging Model Loading")
    print("=" * 40)
    
    models_path = Path("models")
    data_path = Path("data")
    
    # Check if directories exist
    print("📁 Checking directories...")
    print(f"  Models path: {models_path.exists()}")
    print(f"  Data path: {data_path.exists()}")
    
    # Check model files
    print("\n📦 Checking model files...")
    model_files = {
        'random_forest': 'random_forest_fine_tuned.pkl',
        'neural_network': 'neural_network_fine_tuned.pkl',
        'ensemble': 'ensemble_fine_tuned.pkl'
    }
    
    for name, file in model_files.items():
        model_path = models_path / file
        if model_path.exists():
            print(f"  ✅ {name}: {file} exists")
            print(f"     Size: {model_path.stat().st_size / 1024:.1f} KB")
        else:
            print(f"  ❌ {name}: {file} missing!")
    
    # Check data files
    print("\n📊 Checking data files...")
    data_files = {
        'scaler': 'scaler.pkl',
        'metadata': 'metadata_itu.pkl'
    }
    
    for name, file in data_files.items():
        data_file_path = data_path / file
        if data_file_path.exists():
            print(f"  ✅ {name}: {file} exists")
            print(f"     Size: {data_file_path.stat().st_size / 1024:.1f} KB")
        else:
            print(f"  ❌ {name}: {file} missing!")
    
    # Try loading models directly
    print("\n🤖 Testing model loading...")
    for name, file in model_files.items():
        model_path = models_path / file
        if model_path.exists():
            try:
                model = joblib.load(model_path)
                print(f"  ✅ {name}: Loaded successfully")
                print(f"     Type: {type(model)}")
                if hasattr(model, 'predict'):
                    print(f"     Has predict method: ✅")
                else:
                    print(f"     Has predict method: ❌")
            except Exception as e:
                print(f"  ❌ {name}: Failed to load - {e}")
        else:
            print(f"  ❌ {name}: File not found")
    
    # Try loading scaler
    print("\n🔧 Testing scaler loading...")
    scaler_path = data_path / "scaler.pkl"
    if scaler_path.exists():
        try:
            scaler = joblib.load(scaler_path)
            print(f"  ✅ Scaler: Loaded successfully")
            print(f"     Type: {type(scaler)}")
            if hasattr(scaler, 'transform'):
                print(f"     Has transform method: ✅")
            else:
                print(f"     Has transform method: ❌")
        except Exception as e:
            print(f"  ❌ Scaler: Failed to load - {e}")
    else:
        print(f"  ❌ Scaler: File not found")
    
    # Try loading metadata
    print("\n📋 Testing metadata loading...")
    metadata_path = data_path / "metadata_itu.pkl"
    if metadata_path.exists():
        try:
            metadata = joblib.load(metadata_path)
            print(f"  ✅ Metadata: Loaded successfully")
            print(f"     Keys: {list(metadata.keys())}")
        except Exception as e:
            print(f"  ❌ Metadata: Failed to load - {e}")
    else:
        print(f"  ❌ Metadata: File not found")
    
    # Test prediction with loaded models
    print("\n🧪 Testing predictions with loaded models...")
    try:
        # Load models
        rf_model = joblib.load(models_path / "random_forest_fine_tuned.pkl")
        scaler = joblib.load(data_path / "scaler.pkl")
        
        # Test features
        test_features = np.array([[-85.0, -12.0, 15.0, 95.0, 12.0, 100.0, 80.0]])
        test_features_scaled = scaler.transform(test_features)
        
        # Make prediction
        prediction = rf_model.predict(test_features_scaled)[0]
        print(f"  ✅ Random Forest prediction: {prediction:.4f}")
        
        # Test ensemble
        ensemble = joblib.load(models_path / "ensemble_fine_tuned.pkl")
        ensemble_pred = ensemble.predict(test_features_scaled)[0]
        print(f"  ✅ Ensemble prediction: {ensemble_pred:.4f}")
        
    except Exception as e:
        print(f"  ❌ Prediction test failed: {e}")
    
    print("\n" + "=" * 40)
    print("✅ DEBUG COMPLETED!")
    print("=" * 40)

if __name__ == "__main__":
    debug_model_loading() 