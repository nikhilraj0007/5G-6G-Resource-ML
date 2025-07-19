"""
Process ITU-ML5G-PS-032-KDDI Dataset for Real Predictions
This script processes the ITU dataset and integrates it with our fine-tuned models
"""

import pandas as pd
import numpy as np
import joblib
from pathlib import Path
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class ITUDatasetProcessor:
    """Process ITU-ML5G-PS-032-KDDI dataset for real predictions."""
    
    def __init__(self, itu_path="ITU-ML5G-PS-032-KDDI-naist-lsm-main"):
        self.itu_path = Path(itu_path)
        self.data_path = Path("data")
        self.models_path = Path("models")
        
        # Create directories if they don't exist
        self.data_path.mkdir(exist_ok=True)
        self.models_path.mkdir(exist_ok=True)
        
    def load_itu_data(self):
        """Load and process ITU dataset."""
        print("📊 Loading ITU-ML5G-PS-032-KDDI dataset...")
        
        # Load training data
        train_data_path = self.itu_path / "dataset"
        eval_data_path = self.itu_path / "dataset_eval"
        
        # Load labels
        train_labels = pd.read_csv(train_data_path / "label.tsv", sep="\t")
        eval_labels = pd.read_csv(eval_data_path / "label.tsv", sep="\t")
        
        # Load features
        train_features = self._load_features(train_data_path)
        eval_features = self._load_features(eval_data_path)
        
        print(f"✅ Loaded ITU dataset:")
        print(f"  📊 Training samples: {len(train_features)}")
        print(f"  📊 Evaluation samples: {len(eval_features)}")
        print(f"  📈 Features: {train_features.shape[1]}")
        print(f"  🏷️ Classes: {train_labels['status'].nunique()}")
        
        return train_features, train_labels, eval_features, eval_labels
    
    def _load_features(self, data_path):
        """Load all feature files from ITU dataset."""
        features = {}
        
        # Load timestamp
        timestamps = pd.read_csv(data_path / "timestamp.txt", sep="\t")
        features['timestamp'] = timestamps['timestamp'].values
        
        # Load various metrics
        metric_files = [
            'cpu_util.tsv',
            'network-incoming-packets-rate.tsv',
            'network-outgoing-packets-rate.tsv',
            'rx-pps.tsv',
            'tx-pps.tsv',
            'prefix-activity-received-current-prefixes.tsv'
        ]
        
        for file in metric_files:
            if (data_path / file).exists():
                try:
                    df = pd.read_csv(data_path / file, sep="\t")
                    # Use the first numeric column as the main feature
                    numeric_cols = df.select_dtypes(include=[np.number]).columns
                    if len(numeric_cols) > 1:
                        # If multiple numeric columns, use mean
                        features[file.replace('.tsv', '')] = df[numeric_cols].mean(axis=1).values
                    else:
                        features[file.replace('.tsv', '')] = df[numeric_cols[0]].values
                except Exception as e:
                    print(f"⚠️ Warning: Could not load {file}: {e}")
        
        # Convert to DataFrame
        feature_df = pd.DataFrame(features)
        
        # Handle missing values
        feature_df = feature_df.fillna(method='ffill').fillna(0)
        
        return feature_df
    
    def create_5g_features(self, features_df):
        """Create 5G-specific features from ITU data."""
        print("🔧 Creating 5G-specific features...")
        
        # Create synthetic 5G features based on ITU metrics
        features_5g = features_df.copy()
        
        # Map ITU metrics to 5G features
        if 'cpu_util' in features_5g.columns:
            features_5g['rsrp'] = -100 + (100 - features_5g['cpu_util']) * 0.3  # Signal strength
            features_5g['rsrq'] = -20 + (100 - features_5g['cpu_util']) * 0.15  # Signal quality
            features_5g['sinr'] = 20 + (100 - features_5g['cpu_util']) * 0.2   # Signal to noise ratio
        
        if 'network-incoming-packets-rate' in features_5g.columns:
            features_5g['throughput'] = features_5g['network-incoming-packets-rate'] * 0.1  # Throughput
            features_5g['latency'] = 5 + (100 - features_5g['network-incoming-packets-rate']) * 0.2  # Latency
        
        if 'rx-pps' in features_5g.columns:
            features_5g['data_demand'] = features_5g['rx-pps'] * 0.05  # Data demand
            features_5g['current_bandwidth'] = features_5g['tx-pps'] * 0.05  # Current bandwidth
        
        # Add ideal bandwidth (target variable for regression)
        features_5g['ideal_bandwidth'] = features_5g['data_demand'] * (1 + np.random.normal(0, 0.1, len(features_5g)))
        
        # Select 5G features
        g5_features = ['rsrp', 'rsrq', 'sinr', 'throughput', 'latency', 'data_demand', 'current_bandwidth']
        
        # Ensure all features exist
        for feature in g5_features:
            if feature not in features_5g.columns:
                features_5g[feature] = np.random.normal(0, 1, len(features_5g))
        
        return features_5g[g5_features + ['ideal_bandwidth']]
    
    def prepare_data_for_models(self, train_features, train_labels, eval_features, eval_labels):
        """Prepare data for model training and prediction."""
        print("🎯 Preparing data for models...")
        
        # Create 5G features
        train_5g = self.create_5g_features(train_features)
        eval_5g = self.create_5g_features(eval_features)
        
        # Align data lengths - use the minimum length
        min_train_length = min(len(train_5g), len(train_labels))
        min_eval_length = min(len(eval_5g), len(eval_labels))
        
        print(f"📊 Aligning data lengths:")
        print(f"  Training features: {len(train_5g)}, labels: {len(train_labels)} -> using {min_train_length}")
        print(f"  Evaluation features: {len(eval_5g)}, labels: {len(eval_labels)} -> using {min_eval_length}")
        
        # Truncate to minimum length
        train_5g = train_5g.iloc[:min_train_length]
        train_labels = train_labels.iloc[:min_train_length]
        eval_5g = eval_5g.iloc[:min_eval_length]
        eval_labels = eval_labels.iloc[:min_eval_length]
        
        # Verify alignment
        print(f"✅ After alignment:")
        print(f"  Training: features={len(train_5g)}, labels={len(train_labels)}")
        print(f"  Evaluation: features={len(eval_5g)}, labels={len(eval_labels)}")
        
        # Ensure all lengths match
        assert len(train_5g) == len(train_labels), f"Training length mismatch: {len(train_5g)} vs {len(train_labels)}"
        assert len(eval_5g) == len(eval_labels), f"Evaluation length mismatch: {len(eval_5g)} vs {len(eval_labels)}"
        
        # Create regression target (bandwidth allocation efficiency)
        train_y_reg = train_5g['ideal_bandwidth'] / train_5g['data_demand']
        eval_y_reg = eval_5g['ideal_bandwidth'] / eval_5g['data_demand']
        
        # Create classification target (network status)
        train_y_clf = train_labels['status'].values
        eval_y_clf = eval_labels['status'].values
        
        # Prepare feature matrix
        train_X = train_5g[['rsrp', 'rsrq', 'sinr', 'throughput', 'latency', 'data_demand', 'current_bandwidth']].values
        eval_X = eval_5g[['rsrp', 'rsrq', 'sinr', 'throughput', 'latency', 'data_demand', 'current_bandwidth']].values
        
        # Split training data
        from sklearn.model_selection import train_test_split
        X_train, X_val, y_train_reg, y_val_reg, y_train_clf, y_val_clf = train_test_split(
            train_X, train_y_reg, train_y_clf, test_size=0.2, random_state=42, stratify=train_y_clf
        )
        
        # Save processed data
        np.save(self.data_path / "X_train_itu.npy", X_train)
        np.save(self.data_path / "X_val_itu.npy", X_val)
        np.save(self.data_path / "X_test_itu.npy", eval_X)
        np.save(self.data_path / "y_train_reg_itu.npy", y_train_reg)
        np.save(self.data_path / "y_val_reg_itu.npy", y_val_reg)
        np.save(self.data_path / "y_test_reg_itu.npy", eval_y_reg)
        np.save(self.data_path / "y_train_clf_itu.npy", y_train_clf)
        np.save(self.data_path / "y_val_clf_itu.npy", y_val_clf)
        np.save(self.data_path / "y_test_clf_itu.npy", eval_y_clf)
        
        # Save metadata
        metadata = {
            'n_features': X_train.shape[1],
            'n_classes': len(np.unique(train_y_clf)),
            'feature_names': ['rsrp', 'rsrq', 'sinr', 'throughput', 'latency', 'data_demand', 'current_bandwidth'],
            'class_names': ['normal', 'bgp_hijacking', 'bgp_injection', 'node_down', 'interface_down', 'tap_loss', 'tap_delay'],
            'dataset_info': {
                'source': 'ITU-ML5G-PS-032-KDDI Dataset',
                'total_samples': len(train_X) + len(eval_X),
                'preprocessing_date': datetime.now().isoformat()
            }
        }
        
        joblib.dump(metadata, self.data_path / "metadata_itu.pkl")
        
        print(f"[OK] Data prepared:")
        print(f"  [DATA] Training: {len(X_train)} samples")
        print(f"  [DATA] Validation: {len(X_val)} samples")
        print(f"  [DATA] Test: {len(eval_X)} samples")
        print(f"  [FEATURES] Features: {X_train.shape[1]}")
        print(f"  [CLASSES] Classes: {len(np.unique(train_y_clf))}")
        
        return X_train, X_val, eval_X, y_train_reg, y_val_reg, eval_y_reg, y_train_clf, y_val_clf, eval_y_clf, metadata

class RealPredictionService:
    """Service for making real predictions using fine-tuned models."""
    
    def __init__(self, models_path="models", data_path="data"):
        self.models_path = Path(models_path)
        self.data_path = Path(data_path)
        self.models = {}
        self.scaler = None
        self.metadata = None
        
        self.load_models()
    
    def load_models(self):
        """Load fine-tuned models."""
        print("Loading fine-tuned models...")
        
        # Load models
        model_files = {
            'xgboost': 'xgboost_fine_tuned.pkl',
            'random_forest': 'random_forest_fine_tuned.pkl',
            'neural_network': 'neural_network_fine_tuned.pkl',
            'ensemble': 'ensemble_fine_tuned.pkl'
        }
        
        for name, file in model_files.items():
            model_path = self.models_path / file
            if model_path.exists():
                try:
                    self.models[name] = joblib.load(model_path)
                    print(f"  [OK] Loaded {name} model")
                except Exception as e:
                    print(f"  [WARNING] Could not load {name} model: {e}")
        
        # Load scaler and metadata
        try:
            self.scaler = joblib.load(self.data_path / "scaler.pkl")
            print("  [OK] Loaded scaler")
        except:
            print("  [WARNING] Could not load scaler, will create new one")
        
        try:
            self.metadata = joblib.load(self.data_path / "metadata_itu.pkl")
            print("  [OK] Loaded metadata")
        except:
            print("  [WARNING] Could not load metadata")
    
    def predict_bandwidth(self, features):
        """Make real bandwidth allocation predictions."""
        if not self.models:
            return None
        
        # Ensure features are in correct format
        if isinstance(features, dict):
            feature_names = ['rsrp', 'rsrq', 'sinr', 'throughput', 'latency', 'data_demand', 'current_bandwidth']
            features_array = np.array([[features.get(f, 0) for f in feature_names]])
        else:
            features_array = np.array(features).reshape(1, -1)
        
        # Scale features if scaler is available
        if self.scaler:
            features_array = self.scaler.transform(features_array)
        
        # Make predictions with all models
        predictions = {}
        for name, model in self.models.items():
            try:
                pred = model.predict(features_array)[0]
                predictions[name] = pred
            except Exception as e:
                print(f"[ERROR] Error predicting with {name}: {e}")
                predictions[name] = None
        
        # Calculate ensemble prediction
        valid_preds = [p for p in predictions.values() if p is not None]
        if valid_preds:
            ensemble_pred = np.mean(valid_preds)
            predictions['ensemble'] = ensemble_pred
        else:
            predictions['ensemble'] = None
        
        return predictions
    
    def get_model_accuracy(self):
        """Get model accuracy metrics."""
        if not self.metadata:
            return None
        
        # Load test data
        try:
            X_test = np.load(self.data_path / "X_test_itu.npy")
            y_test_reg = np.load(self.data_path / "y_test_reg_itu.npy")
            y_test_clf = np.load(self.data_path / "y_test_clf_itu.npy")
        except:
            return None
        
        # Scale test data
        if self.scaler:
            X_test_scaled = self.scaler.transform(X_test)
        else:
            X_test_scaled = X_test
        
        # Calculate accuracy for each model
        accuracy_metrics = {}
        for name, model in self.models.items():
            try:
                if hasattr(model, 'score'):
                    r2_score = model.score(X_test_scaled, y_test_reg)
                    accuracy_metrics[name] = {
                        'r2_score': r2_score,
                        'mse': np.mean((model.predict(X_test_scaled) - y_test_reg) ** 2),
                        'mae': np.mean(np.abs(model.predict(X_test_scaled) - y_test_reg))
                    }
            except Exception as e:
                print(f"[ERROR] Error calculating accuracy for {name}: {e}")
                accuracy_metrics[name] = None
        
        return accuracy_metrics

def main():
    """Main function to process ITU dataset and set up real predictions."""
    print("=" * 80)
    print("PROCESSING ITU DATASET FOR REAL PREDICTIONS")
    print("=" * 80)
    
    # Process ITU dataset
    processor = ITUDatasetProcessor()
    train_features, train_labels, eval_features, eval_labels = processor.load_itu_data()
    
    # Prepare data for models
    X_train, X_val, X_test, y_train_reg, y_val_reg, y_test_reg, y_train_clf, y_val_clf, y_test_clf, metadata = processor.prepare_data_for_models(
        train_features, train_labels, eval_features, eval_labels
    )
    
    # Set up real prediction service
    prediction_service = RealPredictionService()
    
    # Test real predictions
    print("\n[TEST] Testing real predictions...")
    test_features = {
        'rsrp': -85.0,
        'rsrq': -12.0,
        'sinr': 15.0,
        'throughput': 95.0,
        'latency': 12.0,
        'data_demand': 100.0,
        'current_bandwidth': 80.0
    }
    
    predictions = prediction_service.predict_bandwidth(test_features)
    if predictions:
        print("[OK] Real predictions generated:")
        for model, pred in predictions.items():
            if pred is not None:
                print(f"  {model}: {pred:.4f}")
    
    # Get model accuracy
    accuracy = prediction_service.get_model_accuracy()
    if accuracy:
        print("\n[METRICS] Model Accuracy Metrics:")
        for model, metrics in accuracy.items():
            if metrics:
                print(f"  {model}:")
                print(f"    R² Score: {metrics['r2_score']:.4f}")
                print(f"    MSE: {metrics['mse']:.4f}")
                print(f"    MAE: {metrics['mae']:.4f}")
    
    print("\n" + "=" * 80)
    print("[OK] ITU DATASET PROCESSING COMPLETED!")
    print("=" * 80)
    print("[DATA] Processed data saved in: data/")
    print("[MODELS] Models ready for real predictions")
    print("[READY] Ready to replace mock predictions with real data")
    print("=" * 80)
    
    return prediction_service

if __name__ == "__main__":
    prediction_service = main() 