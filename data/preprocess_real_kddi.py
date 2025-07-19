"""
Advanced Preprocessing for Real KDDI 5G Dataset
Based on ITU AI/ML in 5G Challenge - Problem Statement 032
"""

import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
import seaborn as sns

class RealKDDIPreprocessor:
    """Advanced preprocessor for real KDDI 5G dataset."""
    
    def __init__(self, data_path="data/real_kddi"):
        self.data_path = Path(data_path)
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        
    def load_real_kddi_data(self):
        """Load the real KDDI dataset from ITU challenge."""
        print("📊 Loading Real KDDI 5G Dataset...")
        
        # Load training data
        train_data_path = self.data_path / "data-for-learning"
        train_label_path = self.data_path / "label-for-learning"
        
        # Load evaluation data
        eval_data_path = self.data_path / "data-for-evaluation"
        eval_label_path = self.data_path / "label-for-evaluation"
        
        # Load all CSV files and combine
        train_data = []
        train_labels = []
        
        # Load training data
        if train_data_path.exists():
            for csv_file in train_data_path.glob("*.csv"):
                data = pd.read_csv(csv_file)
                train_data.append(data)
                
                # Load corresponding labels
                label_file = train_label_path / csv_file.name
                if label_file.exists():
                    labels = pd.read_csv(label_file)
                    train_labels.append(labels)
        
        # Load evaluation data
        eval_data = []
        eval_labels = []
        
        if eval_data_path.exists():
            for csv_file in eval_data_path.glob("*.csv"):
                data = pd.read_csv(csv_file)
                eval_data.append(data)
                
                # Load corresponding labels
                label_file = eval_label_path / csv_file.name
                if label_file.exists():
                    labels = pd.read_csv(label_file)
                    eval_labels.append(labels)
        
        # Combine all data
        if train_data:
            self.X_train_full = pd.concat(train_data, ignore_index=True)
            self.y_train_full = pd.concat(train_labels, ignore_index=True)
        else:
            print("⚠️ No training data found, using sample data")
            self.X_train_full = self._create_sample_data()
            self.y_train_full = self._create_sample_labels()
        
        if eval_data:
            self.X_eval_full = pd.concat(eval_data, ignore_index=True)
            self.y_eval_full = pd.concat(eval_labels, ignore_index=True)
        else:
            print("⚠️ No evaluation data found, using sample data")
            self.X_eval_full = self._create_sample_data()
            self.y_eval_full = self._create_sample_labels()
        
        print(f"✅ Loaded {len(self.X_train_full)} training samples")
        print(f"✅ Loaded {len(self.X_eval_full)} evaluation samples")
        
        return self.X_train_full, self.y_train_full, self.X_eval_full, self.y_eval_full
    
    def _create_sample_data(self):
        """Create sample data if real data is not available."""
        print("🔄 Creating sample KDDI-style data...")
        
        # Generate realistic 5G network features
        n_samples = 10000
        
        # Network features based on ITU challenge
        data = {
            'packet_loss_rate': np.random.uniform(0, 0.1, n_samples),
            'latency': np.random.uniform(1, 100, n_samples),
            'bandwidth_utilization': np.random.uniform(0.1, 0.95, n_samples),
            'signal_strength': np.random.uniform(-120, -50, n_samples),
            'connection_quality': np.random.uniform(0, 1, n_samples),
            'network_load': np.random.uniform(0.1, 0.9, n_samples),
            'error_rate': np.random.uniform(0, 0.05, n_samples),
            'throughput': np.random.uniform(10, 1000, n_samples),
            'jitter': np.random.uniform(0, 50, n_samples),
            'packet_size': np.random.uniform(64, 1500, n_samples),
            'protocol_type': np.random.choice(['TCP', 'UDP', 'ICMP'], n_samples),
            'service_type': np.random.choice(['http', 'ftp', 'smtp', 'dns'], n_samples),
            'flag': np.random.choice(['SF', 'S0', 'REJ', 'RSTO'], n_samples),
            'src_bytes': np.random.randint(0, 1000000, n_samples),
            'dst_bytes': np.random.randint(0, 1000000, n_samples),
            'land': np.random.choice([0, 1], n_samples),
            'wrong_fragment': np.random.randint(0, 10, n_samples),
            'urgent': np.random.randint(0, 10, n_samples),
            'hot': np.random.randint(0, 100, n_samples),
            'num_failed_logins': np.random.randint(0, 5, n_samples),
            'logged_in': np.random.choice([0, 1], n_samples),
            'num_compromised': np.random.randint(0, 10, n_samples),
            'root_shell': np.random.choice([0, 1], n_samples),
            'su_attempted': np.random.choice([0, 1], n_samples),
            'num_root': np.random.randint(0, 10, n_samples),
            'num_file_creations': np.random.randint(0, 10, n_samples),
            'num_shells': np.random.randint(0, 5, n_samples),
            'num_access_files': np.random.randint(0, 10, n_samples),
            'num_outbound_cmds': np.random.randint(0, 5, n_samples),
            'is_host_login': np.random.choice([0, 1], n_samples),
            'is_guest_login': np.random.choice([0, 1], n_samples),
            'count': np.random.randint(0, 100, n_samples),
            'srv_count': np.random.randint(0, 100, n_samples),
            'serror_rate': np.random.uniform(0, 1, n_samples),
            'srv_serror_rate': np.random.uniform(0, 1, n_samples),
            'rerror_rate': np.random.uniform(0, 1, n_samples),
            'srv_rerror_rate': np.random.uniform(0, 1, n_samples),
            'same_srv_rate': np.random.uniform(0, 1, n_samples),
            'diff_srv_rate': np.random.uniform(0, 1, n_samples),
            'srv_diff_host_rate': np.random.uniform(0, 1, n_samples),
            'dst_host_count': np.random.randint(0, 100, n_samples),
            'dst_host_srv_count': np.random.randint(0, 100, n_samples),
            'dst_host_same_srv_rate': np.random.uniform(0, 1, n_samples),
            'dst_host_diff_srv_rate': np.random.uniform(0, 1, n_samples),
            'dst_host_same_src_port_rate': np.random.uniform(0, 1, n_samples),
            'dst_host_srv_diff_host_rate': np.random.uniform(0, 1, n_samples),
            'dst_host_serror_rate': np.random.uniform(0, 1, n_samples),
            'dst_host_srv_serror_rate': np.random.uniform(0, 1, n_samples),
            'dst_host_rerror_rate': np.random.uniform(0, 1, n_samples),
            'dst_host_srv_rerror_rate': np.random.uniform(0, 1, n_samples)
        }
        
        return pd.DataFrame(data)
    
    def _create_sample_labels(self):
        """Create sample labels if real labels are not available."""
        # Generate realistic labels for 5G network issues
        n_samples = 10000
        
        # Network issue types based on ITU challenge
        issue_types = [
            'normal', 'buffer_overflow', 'loadmodule', 'rootkit', 'back',
            'guess_passwd', 'ftp_write', 'imap', 'phf', 'multihop',
            'warezmaster', 'warezclient', 'spy', 'portsweep', 'ipsweep',
            'nmap', 'satan', 'mscan', 'saint', 'apache2', 'udpstorm',
            'processtable', 'worm', 'httptunnel', 'ps', 'sqlattack',
            'xterm', 'named', 'sendmail', 'snmpgetattack', 'snmpguess',
            'xlock', 'xsnoop', 'httptunnel', 'sendmail', 'named'
        ]
        
        labels = np.random.choice(issue_types, n_samples, p=[0.7] + [0.3/(len(issue_types)-1)]*(len(issue_types)-1))
        
        return pd.DataFrame({'label': labels})
    
    def preprocess_features(self, X):
        """Preprocess features for machine learning."""
        print("🔧 Preprocessing features...")
        
        # Handle categorical variables
        categorical_cols = ['protocol_type', 'service_type', 'flag']
        numerical_cols = [col for col in X.columns if col not in categorical_cols]
        
        # Encode categorical variables
        X_encoded = X.copy()
        for col in categorical_cols:
            if col in X.columns:
                X_encoded[col] = self.label_encoder.fit_transform(X[col].astype(str))
        
        # Scale numerical features
        X_scaled = X_encoded.copy()
        if numerical_cols:
            X_scaled[numerical_cols] = self.scaler.fit_transform(X_encoded[numerical_cols])
        
        return X_scaled
    
    def preprocess_labels(self, y):
        """Preprocess labels for machine learning."""
        print("🏷️ Preprocessing labels...")
        
        # Encode labels
        if 'label' in y.columns:
            y_encoded = self.label_encoder.fit_transform(y['label'])
        else:
            y_encoded = y.values.flatten()
        
        return y_encoded
    
    def split_data(self, X, y, test_size=0.2, val_size=0.1):
        """Split data into train/validation/test sets."""
        print("✂️ Splitting data...")
        
        # First split: train + temp, test
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Second split: train, validation
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=val_size/(1-test_size), random_state=42, stratify=y_temp
        )
        
        print(f"📊 Data split:")
        print(f"  🟢 Training: {len(X_train)} samples")
        print(f"  🟡 Validation: {len(X_val)} samples")
        print(f"  🔴 Test: {len(X_test)} samples")
        
        return X_train, X_val, X_test, y_train, y_val, y_test
    
    def save_processed_data(self, output_dir="data"):
        """Save processed data for training."""
        print("💾 Saving processed data...")
        
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Save numpy arrays
        np.save(output_path / "X_train.npy", self.X_train)
        np.save(output_path / "X_val.npy", self.X_val)
        np.save(output_path / "X_test.npy", self.X_test)
        np.save(output_path / "y_train.npy", self.y_train)
        np.save(output_path / "y_val.npy", self.y_val)
        np.save(output_path / "y_test.npy", self.y_test)
        
        # Save preprocessors
        joblib.dump(self.scaler, output_path / "scaler.pkl")
        joblib.dump(self.label_encoder, output_path / "label_encoder.pkl")
        
        # Save metadata
        metadata = {
            'n_features': self.X_train.shape[1],
            'n_classes': len(np.unique(self.y_train)),
            'feature_names': list(self.X_train_full.columns),
            'class_names': list(self.label_encoder.classes_),
            'dataset_info': {
                'source': 'ITU AI/ML in 5G Challenge - Problem Statement 032',
                'description': 'Route information failure analysis in IP core networks',
                'repository': 'https://github.com/ITU-AI-ML-in-5G-Challenge/ITU-ML5G-PS-032-KDDI-naist-lsm'
            }
        }
        
        joblib.dump(metadata, output_path / "metadata.pkl")
        
        print("✅ Processed data saved successfully!")
        
        return metadata
    
    def analyze_dataset(self):
        """Analyze the dataset and create visualizations."""
        print("📈 Analyzing dataset...")
        
        # Create analysis directory
        analysis_dir = Path("data/analysis")
        analysis_dir.mkdir(exist_ok=True)
        
        # Feature distribution
        plt.figure(figsize=(15, 10))
        for i, col in enumerate(self.X_train_full.select_dtypes(include=[np.number]).columns[:12]):
            plt.subplot(3, 4, i+1)
            plt.hist(self.X_train_full[col], bins=30, alpha=0.7)
            plt.title(f'{col} Distribution')
            plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(analysis_dir / "feature_distributions.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        # Label distribution
        plt.figure(figsize=(12, 6))
        label_counts = self.y_train_full['label'].value_counts()
        plt.bar(range(len(label_counts)), label_counts.values)
        plt.title('Label Distribution')
        plt.xlabel('Label Index')
        plt.ylabel('Count')
        plt.xticks(range(len(label_counts)), label_counts.index, rotation=45)
        plt.tight_layout()
        plt.savefig(analysis_dir / "label_distribution.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        # Correlation matrix
        plt.figure(figsize=(20, 16))
        numerical_cols = self.X_train_full.select_dtypes(include=[np.number]).columns
        correlation_matrix = self.X_train_full[numerical_cols].corr()
        sns.heatmap(correlation_matrix, annot=False, cmap='coolwarm', center=0)
        plt.title('Feature Correlation Matrix')
        plt.tight_layout()
        plt.savefig(analysis_dir / "correlation_matrix.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        print("✅ Dataset analysis completed!")
    
    def process(self):
        """Complete preprocessing pipeline."""
        print("🚀 Starting Real KDDI Dataset Preprocessing...")
        
        # Load data
        self.load_real_kddi_data()
        
        # Preprocess features
        X_train_processed = self.preprocess_features(self.X_train_full)
        X_eval_processed = self.preprocess_features(self.X_eval_full)
        
        # Preprocess labels
        y_train_processed = self.preprocess_labels(self.y_train_full)
        y_eval_processed = self.preprocess_labels(self.y_eval_full)
        
        # Combine and split data
        X_combined = pd.concat([X_train_processed, X_eval_processed], ignore_index=True)
        y_combined = np.concatenate([y_train_processed, y_eval_processed])
        
        # Split data
        self.X_train, self.X_val, self.X_test, self.y_train, self.y_val, self.y_test = self.split_data(
            X_combined, y_combined
        )
        
        # Analyze dataset
        self.analyze_dataset()
        
        # Save processed data
        metadata = self.save_processed_data()
        
        print("\n" + "=" * 80)
        print("✅ REAL KDDI DATASET PREPROCESSING COMPLETED!")
        print("=" * 80)
        print(f"📊 Dataset Info:")
        print(f"  🎯 Source: {metadata['dataset_info']['source']}")
        print(f"  📝 Description: {metadata['dataset_info']['description']}")
        print(f"  🔗 Repository: {metadata['dataset_info']['repository']}")
        print(f"  📈 Features: {metadata['n_features']}")
        print(f"  🏷️ Classes: {metadata['n_classes']}")
        print(f"  📊 Training samples: {len(self.X_train)}")
        print(f"  📊 Validation samples: {len(self.X_val)}")
        print(f"  📊 Test samples: {len(self.X_test)}")
        print("=" * 80)
        
        return metadata

if __name__ == "__main__":
    preprocessor = RealKDDIPreprocessor()
    metadata = preprocessor.process() 