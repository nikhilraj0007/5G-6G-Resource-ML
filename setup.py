#!/usr/bin/env python3
"""
Setup script for 5G/6G Bandwidth Allocation RL Project
Automates the entire setup process including data preprocessing, model training, and service startup.
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path
import argparse

def run_command(command, description, check=True):
    """Run a shell command with error handling."""
    print(f"\n🔄 {description}...")
    print(f"Running: {command}")
    
    try:
        result = subprocess.run(command, shell=True, check=check, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        if e.stderr:
            print(f"Error output: {e.stderr}")
        return False

def check_python_dependencies():
    """Check if required Python packages are installed."""
    print("\n🔍 Checking Python dependencies...")
    
    required_packages = [
        'numpy', 'pandas', 'scikit-learn', 'stable_baselines3', 
        'gymnasium', 'fastapi', 'uvicorn', 'torch'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} - Missing")
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("Installing missing packages...")
        run_command(f"pip install {' '.join(missing_packages)}", "Installing missing packages")
    
    return len(missing_packages) == 0

def setup_data():
    """Set up the dataset and preprocessing."""
    print("\n📊 Setting up data...")
    
    data_dir = Path("data")
    if not data_dir.exists():
        data_dir.mkdir()
    
    # Run data preprocessing
    if not (data_dir / "X_train.npy").exists():
        success = run_command("python data/preprocess_data.py", "Running data preprocessing")
        if not success:
            print("❌ Data preprocessing failed!")
            return False
    else:
        print("✅ Data already preprocessed")
    
    return True

def setup_model():
    """Set up the RL model training."""
    print("\n🤖 Setting up RL model...")
    
    models_dir = Path("models")
    if not models_dir.exists():
        models_dir.mkdir()
    
    # Run model training
    if not (models_dir / "ppo_5g_kddi_final.zip").exists():
        success = run_command("python rl/train_rl.py", "Training RL model")
        if not success:
            print("❌ Model training failed!")
            return False
    else:
        print("✅ Model already trained")
    
    return True

def setup_frontend():
    """Set up the React frontend."""
    print("\n🌐 Setting up frontend...")
    
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ Frontend directory not found!")
        return False
    
    # Install frontend dependencies
    if not (frontend_dir / "node_modules").exists():
        success = run_command("cd frontend && npm install", "Installing frontend dependencies")
        if not success:
            print("❌ Frontend dependency installation failed!")
            return False
    else:
        print("✅ Frontend dependencies already installed")
    
    return True

def start_backend():
    """Start the FastAPI backend server."""
    print("\n🚀 Starting backend server...")
    
    # Check if backend is already running
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is already running")
            return True
    except requests.RequestException:
        pass
    
    # Start backend
    success = run_command(
        "cd backend && uvicorn rl_api:app --host 0.0.0.0 --port 8000 --reload",
        "Starting FastAPI backend",
        check=False
    )
    
    if success:
        print("✅ Backend started successfully")
        return True
    else:
        print("❌ Failed to start backend")
        return False

def start_frontend():
    """Start the React frontend development server."""
    print("\n🌐 Starting frontend development server...")
    
    # Check if frontend is already running
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print("✅ Frontend is already running")
            return True
    except requests.RequestException:
        pass
    
    # Start frontend
    success = run_command(
        "cd frontend && npm start",
        "Starting React frontend",
        check=False
    )
    
    if success:
        print("✅ Frontend started successfully")
        return True
    else:
        print("❌ Failed to start frontend")
        return False

def check_services():
    """Check if all services are running properly."""
    print("\n🔍 Checking service status...")
    
    services = [
        ("Backend API", "http://localhost:8000/health"),
        ("Frontend", "http://localhost:3000"),
    ]
    
    all_healthy = True
    for service_name, url in services:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {service_name} - Healthy")
            else:
                print(f"⚠️  {service_name} - Status {response.status_code}")
                all_healthy = False
        except requests.RequestException as e:
            print(f"❌ {service_name} - Not responding ({e})")
            all_healthy = False
    
    return all_healthy

def main():
    """Main setup function."""
    parser = argparse.ArgumentParser(description="5G/6G Bandwidth Allocation RL Setup")
    parser.add_argument("--skip-data", action="store_true", help="Skip data preprocessing")
    parser.add_argument("--skip-model", action="store_true", help="Skip model training")
    parser.add_argument("--skip-frontend", action="store_true", help="Skip frontend setup")
    parser.add_argument("--start-services", action="store_true", help="Start services after setup")
    parser.add_argument("--docker", action="store_true", help="Use Docker for setup")
    
    args = parser.parse_args()
    
    print("🚀 5G/6G Bandwidth Allocation RL Setup")
    print("=" * 50)
    
    if args.docker:
        print("\n🐳 Using Docker setup...")
        success = run_command("docker-compose up -d", "Starting services with Docker")
        if success:
            print("✅ Docker services started successfully")
            print("\n📋 Service URLs:")
            print("  Frontend: http://localhost")
            print("  API Docs: http://localhost:8000/docs")
            print("  Health Check: http://localhost/health")
        return
    
    # Check Python dependencies
    if not check_python_dependencies():
        print("❌ Python dependency check failed!")
        return
    
    # Set up data
    if not args.skip_data:
        if not setup_data():
            print("❌ Data setup failed!")
            return
    
    # Set up model
    if not args.skip_model:
        if not setup_model():
            print("❌ Model setup failed!")
            return
    
    # Set up frontend
    if not args.skip_frontend:
        if not setup_frontend():
            print("❌ Frontend setup failed!")
            return
    
    # Start services if requested
    if args.start_services:
        print("\n🚀 Starting services...")
        
        # Start backend
        if not start_backend():
            print("❌ Backend startup failed!")
            return
        
        # Wait for backend to be ready
        print("⏳ Waiting for backend to be ready...")
        time.sleep(5)
        
        # Start frontend
        if not start_frontend():
            print("❌ Frontend startup failed!")
            return
        
        # Check services
        if check_services():
            print("\n🎉 Setup completed successfully!")
            print("\n📋 Service URLs:")
            print("  Frontend: http://localhost:3000")
            print("  API Docs: http://localhost:8000/docs")
            print("  Health Check: http://localhost:8000/health")
        else:
            print("\n⚠️  Setup completed with service issues")
    else:
        print("\n✅ Setup completed successfully!")
        print("\nTo start services manually:")
        print("  Backend: cd backend && uvicorn rl_api:app --reload")
        print("  Frontend: cd frontend && npm start")

if __name__ == "__main__":
    main() 