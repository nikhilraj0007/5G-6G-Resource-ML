"""
Optimized Fine-tuning Script for 5G Resource Allocation Model
Memory-efficient version for systems with limited resources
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

from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize

class OptimizedModelFineTuner:
    """Memory-efficient fine-tuning for 5G resource allocation model."""
    
    def __init__(self, data_path="data", models_path="models"):
        self.data_path = Path(data_path)
        self.models_path = Path(models_path)
        self.models_path.mkdir(exist_ok=True)
        
        # Load existing data and metadata
        self.load_data()
        
        # Initialize scaler
        self.scaler = StandardScaler()
        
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
        
        # Split data
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=0.125, random_state=42
        )
        
        # Scale features
        self.X_train = self.scaler.fit_transform(X_train)
        self.X_val = self.scaler.transform(X_val)
        self.X_test = self.scaler.transform(X_test)
        
        # Convert to numpy arrays
        self.y_train = y_train.values
        self.y_val = y_val.values
        self.y_test = y_test.values
        
        # Save metadata
        self.metadata = {
            'n_features': X.shape[1],
            'feature_names': X.columns.tolist(),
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
        
        print(f"✅ Preprocessed data saved:")
        print(f"  📈 Features: {self.metadata['n_features']}")
        print(f"  📊 Training: {len(self.X_train)} samples")
        print(f"  📊 Validation: {len(self.X_val)} samples")
        print(f"  📊 Test: {len(self.X_test)} samples")
    
    def fine_tune_xgboost(self):
        """Fine-tune XGBoost with memory-efficient approach."""
        print("🚀 Fine-tuning XGBoost...")
        
        # Use smaller parameter grid
        xgb_params = {
            'n_estimators': [100, 200],
            'max_depth': [4, 6],
            'learning_rate': [0.05, 0.1],
            'subsample': [0.8, 0.9]
        }
        
        best_score = -np.inf
        best_model = None
        best_params = None
        
        # Manual grid search to avoid memory issues
        for n_estimators in xgb_params['n_estimators']:
            for max_depth in xgb_params['max_depth']:
                for learning_rate in xgb_params['learning_rate']:
                    for subsample in xgb_params['subsample']:
                        model = xgb.XGBRegressor(
                            n_estimators=n_estimators,
                            max_depth=max_depth,
                            learning_rate=learning_rate,
                            subsample=subsample,
                            random_state=42,
                            n_jobs=1  # Use single thread to avoid memory issues
                        )
                        
                        # Use cross-validation
                        scores = cross_val_score(model, self.X_train, self.y_train, cv=3, scoring='r2')
                        avg_score = scores.mean()
                        
                        if avg_score > best_score:
                            best_score = avg_score
                            best_params = {
                                'n_estimators': n_estimators,
                                'max_depth': max_depth,
                                'learning_rate': learning_rate,
                                'subsample': subsample
                            }
                            best_model = model
        
        # Train best model on full training data
        best_model.fit(self.X_train, self.y_train)
        
        # Evaluate
        train_r2 = best_model.score(self.X_train, self.y_train)
        val_r2 = best_model.score(self.X_val, self.y_val)
        test_r2 = best_model.score(self.X_test, self.y_test)
        
        results = {
            'best_params': best_params,
            'train_r2': train_r2,
            'val_r2': val_r2,
            'test_r2': test_r2
        }
        
        print(f"✅ XGBoost Results:")
        print(f"  🎯 Best params: {best_params}")
        print(f"  📊 Train R²: {train_r2:.4f}")
        print(f"  📊 Validation R²: {val_r2:.4f}")
        print(f"  📊 Test R²: {test_r2:.4f}")
        
        return best_model, results
    
    def fine_tune_random_forest(self):
        """Fine-tune Random Forest."""
        print("🌲 Fine-tuning Random Forest...")
        
        # Use smaller parameter grid
        rf_params = {
            'n_estimators': [100, 200],
            'max_depth': [10, 20],
            'min_samples_split': [2, 5]
        }
        
        best_score = -np.inf
        best_model = None
        best_params = None
        
        # Manual grid search
        for n_estimators in rf_params['n_estimators']:
            for max_depth in rf_params['max_depth']:
                for min_samples_split in rf_params['min_samples_split']:
                    model = RandomForestRegressor(
                        n_estimators=n_estimators,
                        max_depth=max_depth,
                        min_samples_split=min_samples_split,
                        random_state=42,
                        n_jobs=1
                    )
                    
                    scores = cross_val_score(model, self.X_train, self.y_train, cv=3, scoring='r2')
                    avg_score = scores.mean()
                    
                    if avg_score > best_score:
                        best_score = avg_score
                        best_params = {
                            'n_estimators': n_estimators,
                            'max_depth': max_depth,
                            'min_samples_split': min_samples_split
                        }
                        best_model = model
        
        # Train best model
        best_model.fit(self.X_train, self.y_train)
        
        # Evaluate
        train_r2 = best_model.score(self.X_train, self.y_train)
        val_r2 = best_model.score(self.X_val, self.y_val)
        test_r2 = best_model.score(self.X_test, self.y_test)
        
        results = {
            'best_params': best_params,
            'train_r2': train_r2,
            'val_r2': val_r2,
            'test_r2': test_r2
        }
        
        print(f"✅ Random Forest Results:")
        print(f"  🎯 Best params: {best_params}")
        print(f"  📊 Train R²: {train_r2:.4f}")
        print(f"  📊 Validation R²: {val_r2:.4f}")
        print(f"  📊 Test R²: {test_r2:.4f}")
        
        return best_model, results
    
    def fine_tune_neural_network(self):
        """Fine-tune Neural Network."""
        print("🧠 Fine-tuning Neural Network...")
        
        # Use smaller parameter grid
        nn_params = {
            'hidden_layer_sizes': [(50,), (100, 50)],
            'alpha': [0.001, 0.01],
            'learning_rate_init': [0.001, 0.01]
        }
        
        best_score = -np.inf
        best_model = None
        best_params = None
        
        # Manual grid search
        for hidden_layer_sizes in nn_params['hidden_layer_sizes']:
            for alpha in nn_params['alpha']:
                for learning_rate_init in nn_params['learning_rate_init']:
                    model = MLPRegressor(
                        hidden_layer_sizes=hidden_layer_sizes,
                        alpha=alpha,
                        learning_rate_init=learning_rate_init,
                        random_state=42,
                        max_iter=1000
                    )
                    
                    scores = cross_val_score(model, self.X_train, self.y_train, cv=3, scoring='r2')
                    avg_score = scores.mean()
                    
                    if avg_score > best_score:
                        best_score = avg_score
                        best_params = {
                            'hidden_layer_sizes': hidden_layer_sizes,
                            'alpha': alpha,
                            'learning_rate_init': learning_rate_init
                        }
                        best_model = model
        
        # Train best model
        best_model.fit(self.X_train, self.y_train)
        
        # Evaluate
        train_r2 = best_model.score(self.X_train, self.y_train)
        val_r2 = best_model.score(self.X_val, self.y_val)
        test_r2 = best_model.score(self.X_test, self.y_test)
        
        results = {
            'best_params': best_params,
            'train_r2': train_r2,
            'val_r2': val_r2,
            'test_r2': test_r2
        }
        
        print(f"✅ Neural Network Results:")
        print(f"  🎯 Best params: {best_params}")
        print(f"  📊 Train R²: {train_r2:.4f}")
        print(f"  📊 Validation R²: {val_r2:.4f}")
        print(f"  📊 Test R²: {test_r2:.4f}")
        
        return best_model, results
    
    def fine_tune_all_models(self):
        """Fine-tune all models with memory-efficient approach."""
        print("\n🎯 Fine-tuning All Models...")
        
        models = {}
        results = {}
        
        # Fine-tune each model
        models['xgboost'], results['xgboost'] = self.fine_tune_xgboost()
        models['random_forest'], results['random_forest'] = self.fine_tune_random_forest()
        models['neural_network'], results['neural_network'] = self.fine_tune_neural_network()
        
        # Save models
        for model_name, model in models.items():
            joblib.dump(model, self.models_path / f"{model_name}_fine_tuned.pkl")
        
        return models, results
    
    def create_ensemble_model(self, models):
        """Create ensemble model from fine-tuned models."""
        print("\n🎭 Creating Ensemble Model...")
        
        # Create simple ensemble (average predictions)
        class EnsembleModel:
            def __init__(self, models):
                self.models = models
            
            def predict(self, X):
                predictions = []
                for model in self.models.values():
                    pred = model.predict(X)
                    predictions.append(pred)
                return np.mean(predictions, axis=0)
            
            def score(self, X, y):
                y_pred = self.predict(X)
                return r2_score(y, y_pred)
            
            def __getstate__(self):
                # Make the class picklable
                return {'models': self.models}
            
            def __setstate__(self, state):
                # Restore state when unpickling
                self.models = state['models']
        
        ensemble = EnsembleModel(models)
        
        # Evaluate ensemble
        train_r2 = ensemble.score(self.X_train, self.y_train)
        val_r2 = ensemble.score(self.X_val, self.y_val)
        test_r2 = ensemble.score(self.X_test, self.y_test)
        
        print(f"✅ Ensemble Results:")
        print(f"  📊 Train R²: {train_r2:.4f}")
        print(f"  📊 Validation R²: {val_r2:.4f}")
        print(f"  📊 Test R²: {test_r2:.4f}")
        
        # Save ensemble
        joblib.dump(ensemble, self.models_path / "ensemble_fine_tuned.pkl")
        
        return ensemble
    
    def fine_tune_rl_model(self):
        """Fine-tune the RL model with new data."""
        print("\n🤖 Fine-tuning RL Model...")
        
        try:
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
                
                model = PPO("MlpPolicy", env, verbose=1, learning_rate=0.0003, n_steps=1024)
            
            # Fine-tune with new data (shorter training)
            print("🔄 Fine-tuning RL model...")
            model.learn(total_timesteps=10000, progress_bar=True)
            
            # Save fine-tuned model
            model.save(self.models_path / "ppo_5g_fine_tuned.zip")
            
            # Save vector normalization
            if hasattr(model.get_env(), 'venv'):
                model.get_env().venv.vec_normalize.save(self.models_path / "vec_normalize_fine_tuned.pkl")
            
            print("✅ RL model fine-tuned and saved!")
            return model
            
        except Exception as e:
            print(f"⚠️ RL fine-tuning failed: {e}")
            print("Continuing with other models...")
            return None
    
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
        print("🎯 STARTING OPTIMIZED MODEL FINE-TUNING")
        print("=" * 80)
        
        # Fine-tune all models
        models, results = self.fine_tune_all_models()
        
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
    fine_tuner = OptimizedModelFineTuner()
    fine_tuner.run_fine_tuning() 