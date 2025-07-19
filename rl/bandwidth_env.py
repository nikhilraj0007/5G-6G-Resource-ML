"""
Custom Gym Environment for 5G/6G Bandwidth Allocation using Reinforcement Learning.
This environment simulates bandwidth allocation decisions in a 5G network.
"""

import gymnasium as gym
import numpy as np
from gymnasium import spaces
from typing import Tuple, Dict, Any, Optional
import joblib
from pathlib import Path

class BandwidthEnv(gym.Env):
    """
    Custom environment for 5G bandwidth allocation.
    
    The agent observes network conditions and allocates bandwidth to minimize
    under or over allocation compared to actual demand.
    """
    
    def __init__(self, data_path="data", mode="train"):
        super(BandwidthEnv, self).__init__()
        
        self.data_path = Path(data_path)
        self.mode = mode
        
        # Load preprocessed data
        self._load_data()
        
        # Environment parameters
        self.current_step = 0
        self.max_steps = len(self.data) if mode == "train" else 1000
        
        # Action space: bandwidth allocation (0-100)
        self.action_space = spaces.Box(
            low=0, high=100, shape=(1,), dtype=np.float32
        )
        
        # Observation space: [signal_strength, latency, data_demand, current_bandwidth]
        # We'll use 4 key features for the observation
        self.observation_space = spaces.Box(
            low=0, high=100, shape=(4,), dtype=np.float32
        )
        
        # Initialize state
        self.state = None
        self.reset()
        
    def _load_data(self):
        """Load the preprocessed data"""
        if self.mode == "train":
            X = np.load(self.data_path / "X_train.npy")
            y = np.load(self.data_path / "y_train.npy")
        else:
            X = np.load(self.data_path / "X_test.npy")
            y = np.load(self.data_path / "y_test.npy")
            
        # Combine features and targets
        self.data = np.column_stack([X, y])
        
        # Load scaler for denormalization
        try:
            self.scaler = joblib.load(self.data_path / "scaler.pkl")
        except:
            print("Warning: Scaler not found, using identity scaling")
            self.scaler = None
            
    def _get_observation(self, data_row):
        """
        Extract observation from data row.
        Observation: [signal_strength, latency, data_demand, current_bandwidth]
        """
        # Extract key features for observation
        # signal_strength: average of RSRP, RSRQ, SINR (normalized)
        signal_strength = np.mean([data_row[0], data_row[1], data_row[2]])  # RSRP, RSRQ, SINR
        
        latency = data_row[4]  # Latency
        data_demand = data_row[5]  # Data demand
        current_bandwidth = data_row[6]  # Current bandwidth
        
        return np.array([signal_strength, latency, data_demand, current_bandwidth], dtype=np.float32)
    
    def _calculate_reward(self, action, target_bandwidth):
        """
        Calculate reward based on allocation accuracy.
        Reward = -abs(target_bandwidth - allocated_bandwidth)
        """
        allocated_bandwidth = action[0]
        
        # Denormalize if scaler is available
        if self.scaler is not None:
            # For simplicity, we'll scale the target to 0-100 range
            target_normalized = np.clip(target_bandwidth / 200 * 100, 0, 100)
        else:
            target_normalized = np.clip(target_bandwidth / 200 * 100, 0, 100)
        
        # Calculate reward (negative absolute error)
        reward = -abs(target_normalized - allocated_bandwidth)
        
        # Add bonus for perfect allocation
        if abs(target_normalized - allocated_bandwidth) < 5:
            reward += 10
            
        # Penalty for extreme over/under allocation
        if abs(target_normalized - allocated_bandwidth) > 50:
            reward -= 20
            
        return reward
    
    def reset(self, seed: Optional[int] = None) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Reset the environment to initial state"""
        super().reset(seed=seed)
        
        self.current_step = 0
        
        # Get initial state
        data_row = self.data[self.current_step]
        self.state = self._get_observation(data_row)
        
        return self.state, {}
    
    def step(self, action: np.ndarray) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        """
        Take a step in the environment.
        
        Args:
            action: Bandwidth allocation [0-100]
            
        Returns:
            observation: Current state
            reward: Reward for the action
            terminated: Whether episode is done
            truncated: Whether episode was truncated
            info: Additional information
        """
        # Validate action
        action = np.clip(action, 0, 100)
        
        # Get current data row
        data_row = self.data[self.current_step]
        target_bandwidth = data_row[-1]  # Last column is target
        
        # Calculate reward
        reward = self._calculate_reward(action, target_bandwidth)
        
        # Move to next step
        self.current_step += 1
        
        # Check if episode is done
        terminated = self.current_step >= len(self.data)
        truncated = False
        
        # Get next state
        if not terminated:
            next_data_row = self.data[self.current_step]
            self.state = self._get_observation(next_data_row)
        else:
            # Episode ended, keep last state
            pass
        
        # Additional info
        info = {
            "target_bandwidth": target_bandwidth,
            "allocated_bandwidth": action[0],
            "step": self.current_step,
            "signal_strength": self.state[0] if self.state is not None else 0,
            "latency": self.state[1] if self.state is not None else 0,
            "data_demand": self.state[2] if self.state is not None else 0,
            "current_bandwidth": self.state[3] if self.state is not None else 0
        }
        
        return self.state, reward, terminated, truncated, info
    
    def render(self):
        """Render the environment (not implemented for this environment)"""
        pass
    
    def close(self):
        """Close the environment"""
        pass

class BandwidthEnvContinuous(BandwidthEnv):
    """
    Continuous version of the bandwidth environment with more realistic constraints.
    """
    
    def __init__(self, data_path="data", mode="train"):
        super().__init__(data_path, mode)
        
        # More realistic action space with constraints
        self.action_space = spaces.Box(
            low=10, high=200, shape=(1,), dtype=np.float32  # 10-200 Mbps
        )
        
    def _calculate_reward(self, action, target_bandwidth):
        """
        Enhanced reward function with more realistic constraints.
        """
        allocated_bandwidth = action[0]
        
        # Base reward: negative absolute error
        reward = -abs(target_bandwidth - allocated_bandwidth)
        
        # Efficiency bonus: reward for using bandwidth efficiently
        if allocated_bandwidth <= target_bandwidth * 1.1:  # Within 10% of target
            reward += 5
            
        # Penalty for severe over-allocation (waste)
        if allocated_bandwidth > target_bandwidth * 1.5:
            reward -= 15
            
        # Penalty for severe under-allocation (poor service)
        if allocated_bandwidth < target_bandwidth * 0.7:
            reward -= 20
            
        # Smoothness bonus: reward for consistent allocation
        if hasattr(self, 'last_allocation'):
            allocation_change = abs(allocated_bandwidth - self.last_allocation)
            if allocation_change < 10:  # Small changes are good
                reward += 2
        self.last_allocation = allocated_bandwidth
        
        return reward

def create_env(data_path="data", mode="train", env_type="discrete"):
    """
    Factory function to create the appropriate environment.
    
    Args:
        data_path: Path to the data directory
        mode: "train" or "test"
        env_type: "discrete" or "continuous"
        
    Returns:
        BandwidthEnv instance
    """
    if env_type == "continuous":
        return BandwidthEnvContinuous(data_path, mode)
    else:
        return BandwidthEnv(data_path, mode)

if __name__ == "__main__":
    # Test the environment
    env = create_env(mode="train")
    
    print("Environment created successfully!")
    print(f"Action space: {env.action_space}")
    print(f"Observation space: {env.observation_space}")
    
    # Test a few steps
    obs, info = env.reset()
    print(f"Initial observation: {obs}")
    
    for i in range(5):
        action = env.action_space.sample()
        obs, reward, terminated, truncated, info = env.step(action)
        print(f"Step {i+1}: Action={action[0]:.2f}, Reward={reward:.2f}, Target={info['target_bandwidth']:.2f}")
        
        if terminated:
            break
    
    env.close() 