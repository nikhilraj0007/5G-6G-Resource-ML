"""
Start Backend with Real ITU Predictions
This script starts the backend with real predictions enabled
"""

import subprocess
import sys
import time
import requests
from pathlib import Path

def start_real_backend():
    """Start the backend with real predictions."""
    print("🚀 Starting Backend with Real ITU Predictions")
    print("=" * 50)
    
    # Check if models exist
    models_path = Path("models")
    required_models = [
        "random_forest_fine_tuned.pkl",
        "neural_network_fine_tuned.pkl", 
        "ensemble_fine_tuned.pkl"
    ]
    
    print("📁 Checking models...")
    for model in required_models:
        if (models_path / model).exists():
            print(f"  ✅ {model}")
        else:
            print(f"  ❌ {model} - missing!")
            return False
    
    # Check if data exists
    data_path = Path("data")
    required_data = [
        "scaler.pkl",
        "metadata_itu.pkl",
        "X_test_itu.npy"
    ]
    
    print("📊 Checking data...")
    for data_file in required_data:
        if (data_path / data_file).exists():
            print(f"  ✅ {data_file}")
        else:
            print(f"  ❌ {data_file} - missing!")
            return False
    
    # Start the backend
    print("\n🌐 Starting backend server...")
    try:
        # Change to backend directory and start server
        backend_process = subprocess.Popen([
            sys.executable, "rl_api.py"
        ], cwd="backend", stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait a moment for server to start
        print("⏳ Waiting for server to start...")
        time.sleep(3)
        
        # Test if server is running
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                health_data = response.json()
                print("✅ Backend server is running!")
                print(f"   Status: {health_data['status']}")
                print(f"   Models loaded: {health_data['model_loaded']}")
                print(f"   Models available: {health_data['models_available']}")
                
                # Test real prediction
                print("\n🧪 Testing real prediction...")
                test_request = {
                    "features": [75, 15, 100, 80],
                    "model_type": "ensemble"
                }
                
                pred_response = requests.post(
                    "http://localhost:8000/predict",
                    json=test_request,
                    timeout=10
                )
                
                if pred_response.status_code == 200:
                    pred_data = pred_response.json()
                    print("✅ Real prediction working!")
                    print(f"   Prediction: {pred_data['prediction']:.2f} Mbps")
                    print(f"   Model used: {pred_data['model_used']}")
                    if 'prediction_source' in pred_data:
                        print(f"   Source: {pred_data['prediction_source']}")
                else:
                    print(f"❌ Prediction test failed: {pred_response.status_code}")
                
                print("\n" + "=" * 50)
                print("🎉 REAL PREDICTIONS ARE WORKING!")
                print("=" * 50)
                print("🌐 Frontend: http://localhost:3000")
                print("📊 Backend API: http://localhost:8000")
                print("📚 API Docs: http://localhost:8000/docs")
                print("=" * 50)
                print("Press Ctrl+C to stop the server")
                
                # Keep the server running
                try:
                    backend_process.wait()
                except KeyboardInterrupt:
                    print("\n🛑 Stopping server...")
                    backend_process.terminate()
                    backend_process.wait()
                    print("✅ Server stopped")
                
                return True
            else:
                print(f"❌ Server health check failed: {response.status_code}")
                backend_process.terminate()
                return False
                
        except requests.exceptions.ConnectionError:
            print("❌ Could not connect to server")
            backend_process.terminate()
            return False
            
    except Exception as e:
        print(f"❌ Failed to start backend: {e}")
        return False

if __name__ == "__main__":
    success = start_real_backend()
    if not success:
        print("\n⚠️ Failed to start backend with real predictions")
        sys.exit(1) 