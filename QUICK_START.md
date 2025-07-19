# 5G/6G Bandwidth Allocation RL System - Quick Start Guide

## 🚀 System Status

✅ **All systems are working correctly!**

- Backend API: Running on http://localhost:8000
- Frontend: Running on http://localhost:3000
- Mock predictions: Active (no trained model needed)

## 📱 How to Use

### 1. Open the Application
Open your web browser and go to: **http://localhost:3000**

### 2. Available Features

#### 🎯 Bandwidth Predictor
- Adjust network parameters using sliders:
  - **Signal Strength** (0-100 dBm)
  - **Latency** (1-50 ms)
  - **Data Demand** (10-200 Mbps)
  - **Current Bandwidth** (0-150 Mbps)
- Click "Get Prediction" to see optimal bandwidth allocation
- View confidence scores and feature importance

#### 📊 Network Monitor
- Real-time network metrics simulation
- Signal strength, latency, throughput monitoring
- Packet loss and bandwidth utilization tracking
- Connection quality assessment

#### 🧠 Model Information
- View model architecture and configuration
- Performance metrics and training details
- Feature descriptions and model metadata

## 🔧 Technical Details

### Backend API Endpoints
- `GET /health` - System health check
- `GET /model_info` - Model information
- `POST /predict` - Make bandwidth predictions
- `POST /predict_batch` - Batch predictions

### Mock Prediction Logic
Since no trained model is available, the system uses intelligent mock predictions:

- **Good conditions** (signal > 70, latency < 20): Allocate 110% of demand
- **Poor conditions** (signal < 30, latency > 50): Allocate 80% of demand
- **Moderate conditions**: Allocate 95% of demand

### Frontend Features
- Modern React/Next.js interface
- Real-time updates and animations
- Responsive design for all devices
- Tabbed navigation between features

## 🛠️ Development

### Starting the Services

#### Backend (Python/FastAPI)
```bash
cd backend
python rl_api.py
```

#### Frontend (Next.js)
```bash
cd frontend
npm run dev
```

### Testing the Setup
```bash
python test_setup.py
```

## 📊 Sample API Usage

### Health Check
```bash
curl http://localhost:8000/health
```

### Make a Prediction
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [75, 15, 100, 80]}'
```

### Get Model Info
```bash
curl http://localhost:8000/model_info
```

## 🎯 Next Steps

1. **Train a Real Model**: Use the RL training scripts in the `rl/` directory
2. **Add Real Data**: Replace mock predictions with actual 5G network data
3. **Deploy**: Use Docker for production deployment
4. **Extend**: Add more network metrics and prediction features

## 🆘 Troubleshooting

### Frontend Not Loading
- Check if Next.js is running: `npm run dev`
- Verify port 3000 is available
- Check browser console for errors

### Backend API Errors
- Check if Python dependencies are installed: `pip install -r requirements.txt`
- Verify port 8000 is available
- Check backend logs for errors

### Connection Issues
- Ensure both frontend and backend are running
- Check firewall settings
- Verify CORS configuration

## 📞 Support

If you encounter any issues:
1. Run `python test_setup.py` to diagnose problems
2. Check the logs in both frontend and backend terminals
3. Verify all dependencies are installed correctly

---

**🎉 Enjoy using the 5G/6G Bandwidth Allocation RL System!** 