"""
Fine-tuning Script for 5G Resource Allocation Model
Uses existing training data to improve model performance
"""

import os
import sys
import numpy as np
import pandas as pd
import joblib
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
import xgboost as xgb
from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize
import lightgbm as lgb

class ModelFineTuner:
    """Advanced fine-tuning for 5G resource allocation model."""
    
    def __init__(self, data_path="data", models_path="models"):
        self.data_path = Path(data_path)
        self.models_path = Path(models_path)
        self.models_path.mkdir(exist_ok=True)
        
        # Load existing data and metadata
        self.load_data()
        
        # Initialize scalers and encoders
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        
    def load_data(self):
        """Load processed data and metadata."""
        print("📊 Loading 5G training data for fine-tuning...")
        
        # Load raw data
        self.raw_data = pd.read_csv(self.data_path / "raw_5g_data.csv")
        
        # Load preprocessed data if available
        try:
            self.X_train = np.load(self.data_path / "X_train.npy")
            self.X_val = np.load(self.data_path / "X_val.npy")
            self.X_test = np.load(self.data_path / "X_test.npy")
            self.y_train = np.load(self.data_path / "y_train.npy")
            self.y_val = np.load(self.data_path / "y_val.npy")
            self.y_test = np.load(self.data_path / "y_test.npy")
            
            # Load metadata
            self.metadata = joblib.load(self.data_path / "metadata.pkl")
            
            print(f"✅ Loaded preprocessed data:")
            print(f"  📈 Features: {self.metadata['n_features']}")
            print(f"  🏷️ Classes: {self.metadata['n_classes']}")
            print(f"  📊 Training: {len(self.X_train)} samples")
            print(f"  📊 Validation: {len(self.X_val)} samples")
            print(f"  📊 Test: {len(self.X_test)} samples")
            
        except FileNotFoundError:
            print("⚠️ Preprocessed data not found, creating from raw data...")
            self.preprocess_raw_data()
    
    def preprocess_raw_data(self):
        """Preprocess raw 5G data for fine-tuning."""
        print("🔧 Preprocessing raw 5G data...")
        
        # Create features for resource allocation
        X = self.raw_data[['rsrp', 'rsrq', 'sinr', 'throughput', 'latency', 'data_demand', 'current_bandwidth']].copy()
        
        # Create target variable (bandwidth allocation efficiency)
        y = self.raw_data['ideal_bandwidth'] / self.raw_data['data_demand']
        
        # Create categorical labels for classification
        y_categorical = pd.cut(y, bins=[0, 0.8, 0.95, 1.1, float('inf')], 
                              labels=['poor', 'moderate', 'good', 'excellent'])
        
        # Split data
        X_temp, X_test, y_temp, y_test, y_cat_temp, y_cat_test = train_test_split(
            X, y, y_categorical, test_size=0.2, random_state=42, stratify=y_categorical
        )
        
        X_train, X_val, y_train, y_val, y_cat_train, y_cat_val = train_test_split(
            X_temp, y_temp, y_cat_temp, test_size=0.125, random_state=42, stratify=y_cat_temp
        )
        
        # Scale features
        self.X_train = self.scaler.fit_transform(X_train)
        self.X_val = self.scaler.transform(X_val)
        self.X_test = self.scaler.transform(X_test)
        
        # Convert to numpy arrays
        self.y_train = y_train.values
        self.y_val = y_val.values
        self.y_test = y_test.values
        
        self.y_train_cat = self.label_encoder.fit_transform(y_cat_train)
        self.y_val_cat = self.label_encoder.transform(y_cat_val)
        self.y_test_cat = self.label_encoder.transform(y_cat_test)
        
        # Save metadata
        self.metadata = {
            'n_features': X.shape[1],
            'n_classes': len(self.label_encoder.classes_),
            'feature_names': X.columns.tolist(),
            'class_names': self.label_encoder.classes_.tolist(),
            'dataset_info': {
                'source': '5G Resource Allocation Dataset',
                'total_samples': len(self.raw_data),
                'preprocessing_date': datetime.now().isoformat()
            }
        }
        
        # Save processed data
        np.save(self.data_path / "X_train.npy", self.X_train)
        np.save(self.data_path / "X_val.npy", self.X_val)
        np.save(self.data_path / "X_test.npy", self.X_test)
        np.save(self.data_path / "y_train.npy", self.y_train)
        np.save(self.data_path / "y_val.npy", self.y_val)
        np.save(self.data_path / "y_test.npy", self.y_test)
        joblib.dump(self.metadata, self.data_path / "metadata.pkl")
        joblib.dump(self.scaler, self.data_path / "scaler.pkl")
        joblib.dump(self.label_encoder, self.data_path / "label_encoder.pkl")
        
        print(f"✅ Preprocessed data saved:")
        print(f"  📈 Features: {self.metadata['n_features']}")
        print(f"  🏷️ Classes: {self.metadata['n_classes']}")
        print(f"  📊 Training: {len(self.X_train)} samples")
        print(f"  📊 Validation: {len(self.X_val)} samples")
        print(f"  📊 Test: {len(self.X_test)} samples")
    
    def augment_data(self, X, y, factor=2):
        """Augment training data with synthetic samples."""
        print(f"🔄 Augmenting data by factor of {factor}...")
        
        X_augmented = [X]
        y_augmented = [y]
        
        for i in range(factor - 1):
            # Add noise to features
            noise = np.random.normal(0, 0.01, X.shape)
            X_noisy = X + noise
            
            # Add noise to targets
            y_noisy = y + np.random.normal(0, 0.02, y.shape)
            
            X_augmented.append(X_noisy)
            y_augmented.append(y_noisy)
        
        X_combined = np.vstack(X_augmented)
        y_combined = np.hstack(y_augmented)
        
        print(f"✅ Augmented data: {len(X_combined)} samples")
        return X_combined, y_combined
    
    def fine_tune_regression_models(self):
        """Fine-tune regression models for bandwidth allocation."""
        print("\n🎯 Fine-tuning Regression Models...")
        
        # Augment training data
        X_train_aug, y_train_aug = self.augment_data(self.X_train, self.y_train, factor=3)
        
        models = {}
        results = {}
        
        # 1. XGBoost Regression
        print("🚀 Fine-tuning XGBoost...")
        xgb_params = {
            'n_estimators': [500, 1000],
            'max_depth': [6, 8, 10],
            'learning_rate': [0.01, 0.05, 0.1],
            'subsample': [0.8, 0.9],
            'colsample_bytree': [0.8, 0.9]
        }
        
        xgb_model = xgb.XGBRegressor(random_state=42, n_jobs=-1)
        grid_search = GridSearchCV(xgb_model, xgb_params, cv=5, scoring='r2', n_jobs=-1)
        grid_search.fit(X_train_aug, y_train_aug)
        
        models['xgboost'] = grid_search.best_estimator_
        results['xgboost'] = {
            'best_params': grid_search.best_params_,
            'train_r2': grid_search.best_estimator_.score(X_train_aug, y_train_aug),
            'val_r2': grid_search.best_estimator_.score(self.X_val, self.y_val),
            'test_r2': grid_search.best_estimator_.score(self.X_test, self.y_test)
        }
        
        # 2. LightGBM Regression
        print("💡 Fine-tuning LightGBM...")
        lgb_params = {
            'n_estimators': [500, 1000],
            'max_depth': [6, 8, 10],
            'learning_rate': [0.01, 0.05, 0.1],
            'subsample': [0.8, 0.9],
            'colsample_bytree': [0.8, 0.9]
        }
        
        lgb_model = lgb.LGBMRegressor(random_state=42, n_jobs=-1)
        grid_search = GridSearchCV(lgb_model, lgb_params, cv=5, scoring='r2', n_jobs=-1)
        grid_search.fit(X_train_aug, y_train_aug)
        
        models['lightgbm'] = grid_search.best_estimator_
        results['lightgbm'] = {
            'best_params': grid_search.best_params_,
            'train_r2': grid_search.best_estimator_.score(X_train_aug, y_train_aug),
            'val_r2': grid_search.best_estimator_.score(self.X_val, self.y_val),
            'test_r2': grid_search.best_estimator_.score(self.X_test, self.y_test)
        }
        
        # 3. Neural Network Regression
        print("🧠 Fine-tuning Neural Network...")
        nn_params = {
            'hidden_layer_sizes': [(100, 50), (200, 100), (200, 100, 50)],
            'alpha': [0.0001, 0.001, 0.01],
            'learning_rate_init': [0.001, 0.01]
        }
        
        nn_model = MLPClassifier(random_state=42, max_iter=2000)
        grid_search = GridSearchCV(nn_model, nn_params, cv=5, scoring='r2', n_jobs=-1)
        grid_search.fit(X_train_aug, y_train_aug)
        
        models['neural_network'] = grid_search.best_estimator_
        results['neural_network'] = {
            'best_params': grid_search.best_params_,
            'train_r2': grid_search.best_estimator_.score(X_train_aug, y_train_aug),
            'val_r2': grid_search.best_estimator_.score(self.X_val, self.y_val),
            'test_r2': grid_search.best_estimator_.score(self.X_test, self.y_test)
        }
        
        # Print results
        print("\n📊 Fine-tuning Results:")
        for model_name, result in results.items():
            print(f"\n{model_name.upper()}:")
            print(f"  🎯 Best params: {result['best_params']}")
            print(f"  📊 Train R²: {result['train_r2']:.4f}")
            print(f"  📊 Validation R²: {result['val_r2']:.4f}")
            print(f"  📊 Test R²: {result['test_r2']:.4f}")
        
        # Save models
        for model_name, model in models.items():
            joblib.dump(model, self.models_path / f"{model_name}_fine_tuned.pkl")
        
        return models, results
    
    def create_ensemble_model(self, models):
        """Create ensemble model from fine-tuned models."""
        print("\n🎭 Creating Ensemble Model...")
        
        # Create voting regressor
        estimators = [(name, model) for name, model in models.items()]
        ensemble = VotingClassifier(estimators=estimators, voting='soft')
        
        # Train ensemble
        ensemble.fit(self.X_train, self.y_train_cat)
        
        # Evaluate ensemble
        train_acc = ensemble.score(self.X_train, self.y_train_cat)
        val_acc = ensemble.score(self.X_val, self.y_val_cat)
        test_acc = ensemble.score(self.X_test, self.y_test_cat)
        
        print(f"✅ Ensemble Results:")
        print(f"  📊 Train accuracy: {train_acc:.4f}")
        print(f"  📊 Validation accuracy: {val_acc:.4f}")
        print(f"  📊 Test accuracy: {test_acc:.4f}")
        
        # Save ensemble
        joblib.dump(ensemble, self.models_path / "ensemble_fine_tuned.pkl")
        
        return ensemble
    
    def fine_tune_rl_model(self):
        """Fine-tune the RL model with new data."""
        print("\n🤖 Fine-tuning RL Model...")
        
        # Load existing model if available
        model_path = self.models_path / "ppo_5g_kddi_final.zip"
        if model_path.exists():
            print("📥 Loading existing RL model...")
            model = PPO.load(model_path)
        else:
            print("🆕 Creating new RL model...")
            # Create a simple environment for fine-tuning
            from rl.bandwidth_env import BandwidthEnvironment
            env = BandwidthEnvironment()
            env = Monitor(env)
            env = DummyVecEnv([lambda: env])
            env = VecNormalize(env, norm_obs=True, norm_reward=True)
            
            model = PPO("MlpPolicy", env, verbose=1, learning_rate=0.0003, n_steps=2048)
        
        # Fine-tune with new data
        print("🔄 Fine-tuning RL model...")
        model.learn(total_timesteps=50000, progress_bar=True)
        
        # Save fine-tuned model
        model.save(self.models_path / "ppo_5g_fine_tuned.zip")
        
        # Save vector normalization
        if hasattr(model.get_env(), 'venv'):
            model.get_env().venv.vec_normalize.save(self.models_path / "vec_normalize_fine_tuned.pkl")
        
        print("✅ RL model fine-tuned and saved!")
        return model
    
    def generate_fine_tuning_report(self, results):
        """Generate comprehensive fine-tuning report."""
        print("\n📋 Generating Fine-tuning Report...")
        
        report = {
            'fine_tuning_date': datetime.now().isoformat(),
            'dataset_info': self.metadata,
            'model_results': results,
            'recommendations': []
        }
        
        # Find best model
        best_model = max(results.items(), key=lambda x: x[1]['test_r2'])
        report['best_model'] = {
            'name': best_model[0],
            'performance': best_model[1]
        }
        
        # Generate recommendations
        if best_model[1]['test_r2'] > 0.9:
            report['recommendations'].append("Excellent model performance achieved!")
        elif best_model[1]['test_r2'] > 0.8:
            report['recommendations'].append("Good model performance, consider ensemble methods")
        else:
            report['recommendations'].append("Consider additional feature engineering or data augmentation")
        
        # Save report
        report_path = self.models_path / "fine_tuning_report.json"
        import json
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"✅ Fine-tuning report saved to {report_path}")
        return report
    
    def run_fine_tuning(self):
        """Run complete fine-tuning pipeline."""
        print("=" * 80)
        print("🎯 STARTING MODEL FINE-TUNING")
        print("=" * 80)
        
        # Fine-tune regression models
        models, results = self.fine_tune_regression_models()
        
        # Create ensemble
        ensemble = self.create_ensemble_model(models)
        
        # Fine-tune RL model
        rl_model = self.fine_tune_rl_model()
        
        # Generate report
        report = self.generate_fine_tuning_report(results)
        
        print("\n" + "=" * 80)
        print("✅ FINE-TUNING COMPLETED!")
        print("=" * 80)
        print(f"📁 Models saved in: {self.models_path}")
        print(f"📊 Best model: {report['best_model']['name']}")
        print(f"🎯 Best R² score: {report['best_model']['performance']['test_r2']:.4f}")
        print("=" * 80)
        
        return models, ensemble, rl_model, report

if __name__ == "__main__":
    fine_tuner = ModelFineTuner()
    fine_tuner.run_fine_tuning() 