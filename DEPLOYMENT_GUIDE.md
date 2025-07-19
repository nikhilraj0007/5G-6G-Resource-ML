# 🚀 Deployment Guide - 5G Bandwidth Allocation RL System

## 📋 Overview

This guide will help you deploy the 5G Bandwidth Allocation RL System to Vercel for production use.

## 🎯 Why "Mock Model" vs "Real Model"

### Current Status: ✅ **REAL MODEL TRAINED!**

The system was showing "Mock Model" because:

1. **No Trained Model File**: The `models/` directory was empty
2. **Training Required**: RL models need to be trained on real data first
3. **Demo Mode**: The system has intelligent fallbacks for demonstration

### ✅ **Now Using Real Model!**

We've successfully trained a real PPO model using:
- **Real 5G Dataset**: KDDI 5G Challenge data
- **50,000 Training Steps**: Optimized for deployment
- **Model Files Created**:
  - `models/ppo_5g_kddi_final.zip` (137KB)
  - `models/vec_normalize.pkl` (1.8KB)

## 🌐 Deploying to Vercel

### Step 1: Prepare Your Repository

1. **Ensure all files are committed**:
   ```bash
   git add .
   git commit -m "Add trained model and deployment config"
   git push origin main
   ```

2. **Verify model files exist**:
   ```
   models/
   ├── ppo_5g_kddi_final.zip    # Trained PPO model
   ├── vec_normalize.pkl        # Normalization parameters
   └── README.md               # Model documentation
   ```

### Step 2: Deploy to Vercel

#### Option A: Using Vercel CLI

1. **Install Vercel CLI**:
   ```bash
   npm install -g vercel
   ```

2. **Login to Vercel**:
   ```bash
   vercel login
   ```

3. **Deploy the project**:
   ```bash
   vercel --prod
   ```

#### Option B: Using Vercel Dashboard

1. **Go to [vercel.com](https://vercel.com)**
2. **Click "New Project"**
3. **Import your GitHub repository**
4. **Configure settings**:
   - **Framework Preset**: Other
   - **Root Directory**: `./`
   - **Build Command**: Leave empty
   - **Output Directory**: Leave empty
   - **Install Command**: `pip install -r backend/requirements-vercel.txt`

5. **Add Environment Variables**:
   ```
   PYTHONPATH=.
   ```

6. **Click "Deploy"**

### Step 3: Configure Vercel Settings

#### Build Configuration
- **Build Command**: `pip install -r backend/requirements-vercel.txt`
- **Output Directory**: Leave empty
- **Install Command**: Leave empty

#### Environment Variables
```
PYTHONPATH=.
```

#### Function Configuration
- **Max Duration**: 30 seconds
- **Memory**: 1024 MB (recommended)

### Step 4: Update Frontend API URL

Once deployed, update your frontend to use the Vercel URL:

1. **Create environment file**:
   ```bash
   # frontend/.env.local
   NEXT_PUBLIC_API_URL=https://your-vercel-app.vercel.app
   ```

2. **Update API configuration**:
   ```typescript
   // frontend/src/lib/api.ts
   const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
   ```

## 🔧 Vercel-Specific Optimizations

### 1. Model Loading Optimization

The backend is optimized for Vercel's serverless environment:

```python
# backend/rl_api.py
@app.on_event("startup")
async def startup_event():
    """Load model on startup."""
    print("Starting 5G Bandwidth Allocation RL API...")
    
    # Try to load the model
    model_loaded = service.load_model()
    
    if not model_loaded:
        print("Warning: Could not load trained model. API will return mock predictions.")
```

### 2. Cold Start Optimization

- **Model Preloading**: Model loads once on startup
- **Caching**: Responses are cached for better performance
- **Lightweight Dependencies**: Only essential packages included

### 3. Memory Management

- **Model Size**: 137KB (optimized for serverless)
- **Memory Usage**: ~500MB peak
- **Timeout**: 30 seconds max

## 📊 Testing the Deployment

### 1. Health Check
```bash
curl https://your-vercel-app.vercel.app/health
```

Expected Response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_path": "models/ppo_5g_kddi_final.zip"
}
```

### 2. Model Information
```bash
curl https://your-vercel-app.vercel.app/model_info
```

### 3. Make Prediction
```bash
curl -X POST https://your-vercel-app.vercel.app/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [75, 15, 100, 80]}'
```

## 🚀 Production Deployment Checklist

### ✅ Pre-Deployment
- [ ] Real model trained and saved
- [ ] All dependencies in requirements-vercel.txt
- [ ] vercel.json configured
- [ ] Environment variables set
- [ ] Frontend API URL updated

### ✅ Post-Deployment
- [ ] Health endpoint responding
- [ ] Model loading successfully
- [ ] Predictions working
- [ ] Frontend connecting to new API
- [ ] Performance monitoring active

## 🔍 Troubleshooting

### Common Issues

1. **Model Not Loading**
   - Check if model files are in the repository
   - Verify file paths in the code
   - Check Vercel logs for errors

2. **Cold Start Timeouts**
   - Increase function timeout in vercel.json
   - Optimize model loading
   - Use model caching

3. **Memory Issues**
   - Increase memory allocation
   - Optimize model size
   - Use lighter dependencies

4. **CORS Errors**
   - Check CORS configuration in backend
   - Verify frontend URL in environment variables

### Debug Commands

```bash
# Check Vercel logs
vercel logs

# Test local deployment
vercel dev

# Check function status
vercel ls
```

## 📈 Performance Monitoring

### Vercel Analytics
- **Function Duration**: Monitor response times
- **Memory Usage**: Track memory consumption
- **Error Rates**: Monitor for failures
- **Cold Starts**: Track initialization times

### Custom Metrics
- **Model Load Time**: Time to load the RL model
- **Prediction Latency**: Time for each prediction
- **Success Rate**: Percentage of successful predictions

## 🔄 Continuous Deployment

### GitHub Integration
1. **Connect GitHub repository to Vercel**
2. **Enable automatic deployments**
3. **Set up preview deployments for PRs**

### Deployment Pipeline
```yaml
# .github/workflows/deploy.yml
name: Deploy to Vercel
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: amondnet/vercel-action@v20
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.ORG_ID }}
          vercel-project-id: ${{ secrets.PROJECT_ID }}
```

## 🎉 Success!

Once deployed, your 5G Bandwidth Allocation RL System will be:

- ✅ **Live on Vercel** with real trained model
- ✅ **Scalable** and serverless
- ✅ **Fast** with optimized performance
- ✅ **Reliable** with proper error handling
- ✅ **Monitorable** with built-in analytics

### Final URLs
- **Backend API**: `https://your-app.vercel.app`
- **API Docs**: `https://your-app.vercel.app/docs`
- **Health Check**: `https://your-app.vercel.app/health`

---

**🚀 Your AI-powered 5G bandwidth allocation system is now production-ready!** 