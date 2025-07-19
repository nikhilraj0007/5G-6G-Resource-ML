# Model Files

This directory should contain the trained RL model files:

- `ppo_5g_kddi_final.zip` - The trained PPO model
- `vec_normalize.pkl` - Vector normalization parameters (optional)

## Current Status

Since no trained model is available, the API will use mock predictions for testing purposes.

## Mock Predictions

The mock prediction logic uses simple heuristics:
- Good conditions (signal > 70, latency < 20): allocate 110% of demand
- Poor conditions (signal < 30, latency > 50): allocate 80% of demand  
- Moderate conditions: allocate 95% of demand

## Training a Model

To train a new model, run:
```bash
cd rl
python train_rl.py
```

This will create the model files in this directory. 