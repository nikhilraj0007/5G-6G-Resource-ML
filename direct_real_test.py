"""
Direct Real Prediction Test
This script tests real predictions directly without the API
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from process_itu_dataset import RealPredictionService

def test_direct_real_predictions():
    """Test real predictions directly."""
    print("🧪 Direct Real Prediction Test")
    print("=" * 40)
    
    try:
        # Initialize real prediction service
        print("🤖 Initializing Real Prediction Service...")
        prediction_service = RealPredictionService()
        
        if not prediction_service.models:
            print("❌ No models loaded!")
            return False
        
        print(f"✅ Loaded {len(prediction_service.models)} models:")
        for name in prediction_service.models.keys():
            print(f"  - {name}")
        
        # Test predictions
        test_features = {
            'rsrp': -85.0,
            'rsrq': -12.0,
            'sinr': 15.0,
            'throughput': 95.0,
            'latency': 12.0,
            'data_demand': 100.0,
            'current_bandwidth': 80.0
        }
        
        print(f"\n🎯 Testing with features: {test_features}")
        
        predictions = prediction_service.predict_bandwidth(test_features)
        
        if predictions:
            print("✅ Real predictions generated:")
            for model, pred in predictions.items():
                if pred is not None:
                    print(f"  {model}: {pred:.4f}")
        else:
            print("❌ No predictions generated")
            return False
        
        # Test with different features
        test_features2 = {
            'rsrp': -70.0,
            'rsrq': -8.0,
            'sinr': 25.0,
            'throughput': 120.0,
            'latency': 8.0,
            'data_demand': 150.0,
            'current_bandwidth': 100.0
        }
        
        print(f"\n🎯 Testing with high-demand features: {test_features2}")
        
        predictions2 = prediction_service.predict_bandwidth(test_features2)
        
        if predictions2:
            print("✅ High-demand predictions generated:")
            for model, pred in predictions2.items():
                if pred is not None:
                    print(f"  {model}: {pred:.4f}")
        
        # Get model accuracy
        print(f"\n📊 Getting model accuracy...")
        accuracy = prediction_service.get_model_accuracy()
        
        if accuracy:
            print("✅ Model accuracy metrics:")
            for model, metrics in accuracy.items():
                if metrics:
                    print(f"  {model}:")
                    print(f"    R² Score: {metrics['r2_score']:.4f}")
                    print(f"    MSE: {metrics['mse']:.4f}")
                    print(f"    MAE: {metrics['mae']:.4f}")
        
        print("\n" + "=" * 40)
        print("✅ DIRECT REAL PREDICTION TEST COMPLETED!")
        print("=" * 40)
        print("🎉 Real predictions are working correctly!")
        print("🌐 The models are ready for the API!")
        print("=" * 40)
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_direct_real_predictions()
    if success:
        print("\n🎉 Real predictions are working! The issue is in the API integration.")
    else:
        print("\n⚠️ Real predictions have issues.") 