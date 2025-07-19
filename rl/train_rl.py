"""
Reinforcement Learning Training Script for 5G Bandwidth Allocation.
Uses PPO (Proximal Policy Optimization) from Stable-Baselines3.
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import joblib
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import EvalCallback, CheckpointCallback
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize
from stable_baselines3.common.utils import set_random_seed

from bandwidth_env import create_env

class BandwidthRLTrainer:
    """Trainer class for the 5G bandwidth allocation RL agent."""
    
    def __init__(self, 
                 data_path="data",
                 model_path="models",
                 log_path="logs",
                 env_type="discrete"):
        
        self.data_path = Path(data_path)
        self.model_path = Path(model_path)
        self.log_path = Path(log_path)
        self.env_type = env_type
        
        # Create directories
        self.model_path.mkdir(exist_ok=True)
        self.log_path.mkdir(exist_ok=True)
        
        # Training parameters
        self.total_timesteps = 100000
        self.eval_freq = 10000
        self.save_freq = 20000
        
        # Set random seed for reproducibility
        set_random_seed(42)
        
    def create_environments(self):
        """Create training and evaluation environments."""
        print("Creating environments...")
        
        # Training environment
        train_env = create_env(
            data_path=str(self.data_path),
            mode="train",
            env_type=self.env_type
        )
        train_env = Monitor(train_env)
        
        # Evaluation environment
        eval_env = create_env(
            data_path=str(self.data_path),
            mode="test",
            env_type=self.env_type
        )
        eval_env = Monitor(eval_env)
        
        # Vectorize environments
        train_env = DummyVecEnv([lambda: train_env])
        eval_env = DummyVecEnv([lambda: eval_env])
        
        # Normalize observations and rewards
        train_env = VecNormalize(train_env, norm_obs=True, norm_reward=True)
        eval_env = VecNormalize(eval_env, norm_obs=True, norm_reward=True)
        
        return train_env, eval_env
    
    def create_callbacks(self, eval_env):
        """Create training callbacks."""
        # Evaluation callback
        eval_callback = EvalCallback(
            eval_env,
            best_model_save_path=str(self.model_path / "best_model"),
            log_path=str(self.log_path),
            eval_freq=self.eval_freq,
            deterministic=True,
            render=False
        )
        
        # Checkpoint callback
        checkpoint_callback = CheckpointCallback(
            save_freq=self.save_freq,
            save_path=str(self.model_path),
            name_prefix="ppo_5g_kddi"
        )
        
        return [eval_callback, checkpoint_callback]
    
    def create_model(self, env):
        """Create the PPO model."""
        print("Creating PPO model...")
        
        model = PPO(
            "MlpPolicy",
            env,
            learning_rate=3e-4,
            n_steps=2048,
            batch_size=64,
            n_epochs=10,
            gamma=0.99,
            gae_lambda=0.95,
            clip_range=0.2,
            clip_range_vf=None,
            normalize_advantage=True,
            ent_coef=0.01,
            vf_coef=0.5,
            max_grad_norm=0.5,
            use_sde=False,
            sde_sample_freq=-1,
            target_kl=None,
            tensorboard_log=str(self.log_path),
            verbose=1,
            seed=42,
            device="auto"
        )
        
        return model
    
    def train(self):
        """Train the RL agent."""
        print("Starting RL training for 5G bandwidth allocation...")
        
        # Create environments
        train_env, eval_env = self.create_environments()
        
        # Create model
        model = self.create_model(train_env)
        
        # Create callbacks
        callbacks = self.create_callbacks(eval_env)
        
        # Train the model
        print(f"Training for {self.total_timesteps} timesteps...")
        model.learn(
            total_timesteps=self.total_timesteps,
            callback=callbacks,
            progress_bar=True
        )
        
        # Save the final model
        final_model_path = self.model_path / "ppo_5g_kddi_final.zip"
        model.save(str(final_model_path))
        
        # Save the environment normalization
        train_env.save(str(self.model_path / "vec_normalize.pkl"))
        
        print(f"Training completed! Model saved to {final_model_path}")
        
        return model, train_env, eval_env
    
    def evaluate_model(self, model, eval_env, n_eval_episodes=10):
        """Evaluate the trained model."""
        print(f"Evaluating model over {n_eval_episodes} episodes...")
        
        # Reset evaluation environment
        eval_env.reset()
        
        episode_rewards = []
        episode_lengths = []
        allocation_errors = []
        
        for episode in range(n_eval_episodes):
            obs = eval_env.reset()
            episode_reward = 0
            episode_length = 0
            episode_errors = []
            
            done = False
            while not done:
                action, _ = model.predict(obs, deterministic=True)
                obs, reward, done, info = eval_env.step(action)
                
                episode_reward += reward[0]
                episode_length += 1
                
                # Calculate allocation error
                if 'target_bandwidth' in info[0] and 'allocated_bandwidth' in info[0]:
                    target = info[0]['target_bandwidth']
                    allocated = info[0]['allocated_bandwidth']
                    error = abs(target - allocated)
                    episode_errors.append(error)
            
            episode_rewards.append(episode_reward)
            episode_lengths.append(episode_length)
            if episode_errors:
                allocation_errors.append(np.mean(episode_errors))
        
        # Print evaluation results
        print(f"Average episode reward: {np.mean(episode_rewards):.2f} ± {np.std(episode_rewards):.2f}")
        print(f"Average episode length: {np.mean(episode_lengths):.2f} ± {np.std(episode_lengths):.2f}")
        if allocation_errors:
            print(f"Average allocation error: {np.mean(allocation_errors):.2f} ± {np.std(allocation_errors):.2f}")
        
        return {
            'episode_rewards': episode_rewards,
            'episode_lengths': episode_lengths,
            'allocation_errors': allocation_errors
        }
    
    def plot_training_results(self, log_path):
        """Plot training results."""
        try:
            # Load training logs
            log_file = list(Path(log_path).glob("*.csv"))[0]
            logs = pd.read_csv(log_file)
            
            # Create plots
            fig, axes = plt.subplots(2, 2, figsize=(15, 10))
            
            # Episode reward
            axes[0, 0].plot(logs['time/total_timesteps'], logs['train/episode_reward_mean'])
            axes[0, 0].set_title('Training Episode Reward')
            axes[0, 0].set_xlabel('Timesteps')
            axes[0, 0].set_ylabel('Mean Episode Reward')
            
            # Episode length
            axes[0, 1].plot(logs['time/total_timesteps'], logs['train/episode_len_mean'])
            axes[0, 1].set_title('Training Episode Length')
            axes[0, 1].set_xlabel('Timesteps')
            axes[0, 1].set_ylabel('Mean Episode Length')
            
            # Value loss
            if 'train/value_loss' in logs.columns:
                axes[1, 0].plot(logs['time/total_timesteps'], logs['train/value_loss'])
                axes[1, 0].set_title('Value Loss')
                axes[1, 0].set_xlabel('Timesteps')
                axes[1, 0].set_ylabel('Value Loss')
            
            # Policy loss
            if 'train/policy_loss' in logs.columns:
                axes[1, 1].plot(logs['time/total_timesteps'], logs['train/policy_loss'])
                axes[1, 1].set_title('Policy Loss')
                axes[1, 1].set_xlabel('Timesteps')
                axes[1, 1].set_ylabel('Policy Loss')
            
            plt.tight_layout()
            plt.savefig(self.model_path / 'training_results.png', dpi=300, bbox_inches='tight')
            plt.show()
            
        except Exception as e:
            print(f"Could not plot training results: {e}")

def main():
    """Main training function."""
    print("=" * 60)
    print("5G/6G Bandwidth Allocation RL Training")
    print("=" * 60)
    
    # Check if data exists
    data_path = Path("data")
    if not (data_path / "X_train.npy").exists():
        print("Data not found! Please run data preprocessing first:")
        print("python data/preprocess_data.py")
        return
    
    # Create trainer
    trainer = BandwidthRLTrainer(
        data_path="data",
        model_path="models",
        log_path="logs",
        env_type="discrete"
    )
    
    # Train the model
    model, train_env, eval_env = trainer.train()
    
    # Evaluate the model
    eval_results = trainer.evaluate_model(model, eval_env)
    
    # Plot results
    trainer.plot_training_results("logs")
    
    print("\nTraining completed successfully!")
    print(f"Model saved to: {trainer.model_path}")
    print(f"Logs saved to: {trainer.log_path}")

if __name__ == "__main__":
    main() 