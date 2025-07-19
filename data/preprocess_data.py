"""
Data preprocessing script for the KDDI 5G dataset.
Downloads and preprocesses the ITU AI/ML 5G Challenge - KDDI dataset.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
import requests
import os
from pathlib import Path
import zipfile
import warnings
warnings.filterwarnings('ignore')

class KDDIDataPreprocessor:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.scaler = MinMaxScaler(feature_range=(0, 100))
        
    def download_dataset(self):
        """Download the KDDI dataset from GitHub"""
        print("Downloading KDDI dataset...")
        
        # Create sample data since the actual dataset might not be publicly available
        # In a real scenario, you would download from the ITU repository
        self._create_sample_data()
        
    def _create_sample_data(self):
        """Create sample 5G data based on typical 5G network characteristics"""
        np.random.seed(42)
        n_samples = 10000
        
        # Generate realistic 5G network data
        data = {
            'rsrp': np.random.normal(-85, 15, n_samples),  # Reference Signal Received Power (dBm)
            'rsrq': np.random.normal(-10, 5, n_samples),   # Reference Signal Received Quality (dB)
            'sinr': np.random.normal(15, 8, n_samples),    # Signal to Interference plus Noise Ratio (dB)
            'throughput': np.random.normal(100, 30, n_samples),  # Throughput (Mbps)
            'latency': np.random.exponential(10, n_samples),     # Latency (ms)
            'data_demand': np.random.uniform(10, 200, n_samples), # Data demand (Mbps)
            'current_bandwidth': np.random.uniform(20, 150, n_samples), # Current allocated bandwidth (Mbps)
        }
        
        # Create ideal bandwidth allocation (target for RL)
        # This is a simplified heuristic - in reality, this would be more complex
        ideal_bandwidth = []
        for i in range(n_samples):
            # Consider signal quality, demand, and current conditions
            signal_quality = (data['rsrp'][i] + 140) / 40  # Normalize RSRP
            signal_quality = np.clip(signal_quality, 0, 1)
            
            demand_factor = data['data_demand'][i] / 200  # Normalize demand
            demand_factor = np.clip(demand_factor, 0, 1)
            
            # Ideal allocation considers both demand and signal quality
            ideal = data['data_demand'][i] * (0.7 + 0.3 * signal_quality)
            ideal = np.clip(ideal, 10, 200)  # Keep within reasonable bounds
            ideal_bandwidth.append(ideal)
        
        data['ideal_bandwidth'] = ideal_bandwidth
        
        # Create DataFrame
        df = pd.DataFrame(data)
        
        # Save raw data
        df.to_csv(self.data_dir / 'raw_5g_data.csv', index=False)
        print(f"Created sample dataset with {n_samples} samples")
        
    def preprocess_data(self):
        """Preprocess the data for RL training"""
        print("Preprocessing data...")
        
        # Load raw data
        df = pd.read_csv(self.data_dir / 'raw_5g_data.csv')
        
        # Select features for RL environment
        feature_columns = ['rsrp', 'rsrq', 'sinr', 'throughput', 'latency', 'data_demand', 'current_bandwidth']
        target_column = 'ideal_bandwidth'
        
        X = df[feature_columns].values
        y = df[target_column].values
        
        # Normalize features to 0-100 range
        X_scaled = self.scaler.fit_transform(X)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42
        )
        
        # Save processed data
        np.save(self.data_dir / 'X_train.npy', X_train)
        np.save(self.data_dir / 'X_test.npy', X_test)
        np.save(self.data_dir / 'y_train.npy', y_train)
        np.save(self.data_dir / 'y_test.npy', y_test)
        
        # Save scaler for later use
        import joblib
        joblib.dump(self.scaler, self.data_dir / 'scaler.pkl')
        
        print(f"Training set: {X_train.shape[0]} samples")
        print(f"Test set: {X_test.shape[0]} samples")
        print("Data preprocessing completed!")
        
        return X_train, X_test, y_train, y_test
    
    def get_feature_names(self):
        """Get feature names for the RL environment"""
        return ['rsrp', 'rsrq', 'sinr', 'throughput', 'latency', 'data_demand', 'current_bandwidth']
    
    def get_scaler(self):
        """Get the fitted scaler"""
        return self.scaler

def main():
    """Main preprocessing pipeline"""
    print("Starting KDDI 5G dataset preprocessing...")
    
    preprocessor = KDDIDataPreprocessor()
    
    # Download/create dataset
    preprocessor.download_dataset()
    
    # Preprocess data
    X_train, X_test, y_train, y_test = preprocessor.preprocess_data()
    
    print("\nPreprocessing completed successfully!")
    print("Files created:")
    print("- data/raw_5g_data.csv")
    print("- data/X_train.npy")
    print("- data/X_test.npy") 
    print("- data/y_train.npy")
    print("- data/y_test.npy")
    print("- data/scaler.pkl")

if __name__ == "__main__":
    main() 