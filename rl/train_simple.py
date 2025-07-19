"""
Simplified RL Training Script for 5G Bandwidth Allocation.
Quick training without tensorboard for deployment.
"""

import os
import sys
import numpy as np
from pathlib import Path
import joblib
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize
from stable_baselines3.common.utils import set_random_seed

from bandwidth_env import create_env

def train_simple_model():
    """Train a simple PPO model for quick deployment."""
    print("=" * 60)
    print("5G/6G Bandwidth Allocation - Quick Training")
    print("=" * 60)
    
    # Set random seed for reproducibility
    set_random_seed(42)
    
    # Create directories
    model_path = Path("models")
    model_path.mkdir(exist_ok=True)
    
    print("Creating training environment...")
    
    # Create training environment
    train_env = create_env(
        data_path="data",
        mode="train",
        env_type="discrete"
    )
    train_env = Monitor(train_env)
    
    # Vectorize and normalize
    train_env = DummyVecEnv([lambda: train_env])
    train_env = VecNormalize(train_env, norm_obs=True, norm_reward=True)
    
    print("Creating PPO model...")
    
    # Create PPO model with simpler parameters
    model = PPO(
        "MlpPolicy",
        train_env,
        learning_rate=3e-4,
        n_steps=1024,  # Smaller for faster training
        batch_size=32,  # Smaller batch size
        n_epochs=5,     # Fewer epochs
        gamma=0.99,
        gae_lambda=0.95,
        clip_range=0.2,
        ent_coef=0.01,
        vf_coef=0.5,
        max_grad_norm=0.5,
        verbose=1,
        seed=42,
        device="auto"
    )
    
    # Train for fewer timesteps
    total_timesteps = 50000  # Reduced for faster training
    print(f"Training for {total_timesteps} timesteps...")
    
    model.learn(
        total_timesteps=total_timesteps,
        progress_bar=True
    )
    
    # Save the model
    final_model_path = model_path / "ppo_5g_kddi_final.zip"
    model.save(str(final_model_path))
    
    # Save the environment normalization
    train_env.save(str(model_path / "vec_normalize.pkl"))
    
    print(f"✅ Training completed!")
    print(f"📁 Model saved to: {final_model_path}")
    print(f"📁 Normalization saved to: {model_path / 'vec_normalize.pkl'}")
    
    # Test the model
    print("\n🧪 Testing the model...")
    test_env = create_env(
        data_path="data",
        mode="test",
        env_type="discrete"
    )
    test_env = Monitor(test_env)
    test_env = DummyVecEnv([lambda: test_env])
    test_env = VecNormalize(test_env, norm_obs=True, norm_reward=True)
    
    # Load the normalization from training
    test_env.norm_reward = train_env.norm_reward
    test_env.obs_rms = train_env.obs_rms
    
    # Test a few predictions
    obs = test_env.reset()
    total_reward = 0
    
    for step in range(10):
        action, _ = model.predict(obs, deterministic=True)
        obs, reward, done, info = test_env.step(action)
        total_reward += reward[0]
        
        if done:
            break
    
    print(f"🎯 Test completed! Total reward: {total_reward:.2f}")
    print("\n🚀 Model is ready for deployment!")
    
    return model

if __name__ == "__main__":
    train_simple_model() 