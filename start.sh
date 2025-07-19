#!/bin/bash

# Startup script for 5G/6G Bandwidth Allocation RL Application

set -e

echo "Starting 5G/6G Bandwidth Allocation RL Application..."

# Function to handle shutdown
cleanup() {
    echo "Shutting down services..."
    kill $BACKEND_PID $NGINX_PID 2>/dev/null || true
    exit 0
}

# Set up signal handlers
trap cleanup SIGTERM SIGINT

# Check if data exists, if not run preprocessing
if [ ! -f "data/X_train.npy" ]; then
    echo "Data not found. Running preprocessing..."
    python data/preprocess_data.py
fi

# Check if model exists, if not run training
if [ ! -f "models/ppo_5g_kddi_final.zip" ]; then
    echo "Model not found. Running training..."
    python rl/train_rl.py
fi

# Start FastAPI backend
echo "Starting FastAPI backend..."
cd backend
python rl_api.py &
BACKEND_PID=$!
cd ..

# Wait for backend to start
echo "Waiting for backend to start..."
sleep 5

# Check if backend is running
if ! curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "Backend failed to start properly"
    exit 1
fi

echo "Backend is running on http://localhost:8000"

# Start nginx
echo "Starting nginx..."
nginx -g "daemon off;" &
NGINX_PID=$!

echo "Application is running!"
echo "Frontend: http://localhost"
echo "API Docs: http://localhost:8000/docs"
echo "Health Check: http://localhost/health"

# Wait for processes
wait $BACKEND_PID $NGINX_PID 