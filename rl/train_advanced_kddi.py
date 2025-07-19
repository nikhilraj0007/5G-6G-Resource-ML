"""
Advanced Training Script for Real KDDI 5G Dataset
Based on ITU AI/ML in 5G Challenge - Problem Statement 032
Multiple algorithms for maximum accuracy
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

from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import GridSearchCV, cross_val_score
import xgboost as xgb
from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize

class AdvancedKDDITrainer:
    """Advanced trainer for real KDDI 5G dataset with multiple algorithms."""
    
    def __init__(self, data_path="data"):
        self.data_path = Path(data_path)
        self.models_path = Path("models")
        self.models_path.mkdir(exist_ok=True)
        
        # Load data and metadata
        self.load_data()
        
    def load_data(self):
        """Load processed data and metadata."""
        print("📊 Loading processed KDDI data...")
        
        # Load numpy arrays
        self.X_train = np.load(self.data_path / "X_train.npy")
        self.X_val = np.load(self.data_path / "X_val.npy")
        self.X_test = np.load(self.data_path / "X_test.npy")
        self.y_train = np.load(self.data_path / "y_train.npy")
        self.y_val = np.load(self.data_path / "y_val.npy")
        self.y_test = np.load(self.data_path / "X_test.npy")
        
        # Load metadata
        self.metadata = joblib.load(self.data_path / "metadata.pkl")
        
        print(f"✅ Loaded data:")
        print(f"  📈 Features: {self.metadata['n_features']}")
        print(f"  🏷️ Classes: {self.metadata['n_classes']}")
        print(f"  📊 Training: {len(self.X_train)} samples")
        print(f"  📊 Validation: {len(self.X_val)} samples")
        print(f"  📊 Test: {len(self.X_test)} samples")
        print(f"  🎯 Source: {self.metadata['dataset_info']['source']}")
    
    def train_random_forest(self):
        """Train Random Forest with hyperparameter tuning."""
        print("\n🌲 Training Random Forest...")
        
        # Define parameter grid
        param_grid = {
            'n_estimators': [100, 200, 300],
            'max_depth': [10, 20, None],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4]
        }
        
        # Grid search
        rf = RandomForestClassifier(random_state=42, n_jobs=-1)
        grid_search = GridSearchCV(rf, param_grid, cv=5, scoring='accuracy', n_jobs=-1)
        grid_search.fit(self.X_train, self.y_train)
        
        # Best model
        self.rf_model = grid_search.best_estimator_
        
        # Evaluate
        train_acc = self.rf_model.score(self.X_train, self.y_train)
        val_acc = self.rf_model.score(self.X_val, self.y_val)
        test_acc = self.rf_model.score(self.X_test, self.y_test)
        
        print(f"✅ Random Forest Results:")
        print(f"  🎯 Best params: {grid_search.best_params_}")
        print(f"  📊 Train accuracy: {train_acc:.4f}")
        print(f"  📊 Validation accuracy: {val_acc:.4f}")
        print(f"  📊 Test accuracy: {test_acc:.4f}")
        
        # Save model
        joblib.dump(self.rf_model, self.models_path / "random_forest_kddi.pkl")
        
        return self.rf_model, test_acc
    
    def train_xgboost(self):
        """Train XGBoost with hyperparameter tuning."""
        print("\n🚀 Training XGBoost...")
        
        # Define parameter grid
        param_grid = {
            'n_estimators': [100, 200, 300],
            'max_depth': [3, 6, 9],
            'learning_rate': [0.01, 0.1, 0.2],
            'subsample': [0.8, 0.9, 1.0]
        }
        
        # Grid search
        xgb_model = xgb.XGBClassifier(random_state=42, n_jobs=-1)
        grid_search = GridSearchCV(xgb_model, param_grid, cv=5, scoring='accuracy', n_jobs=-1)
        grid_search.fit(self.X_train, self.y_train)
        
        # Best model
        self.xgb_model = grid_search.best_estimator_
        
        # Evaluate
        train_acc = self.xgb_model.score(self.X_train, self.y_train)
        val_acc = self.xgb_model.score(self.X_val, self.y_val)
        test_acc = self.xgb_model.score(self.X_test, self.y_test)
        
        print(f"✅ XGBoost Results:")
        print(f"  🎯 Best params: {grid_search.best_params_}")
        print(f"  📊 Train accuracy: {train_acc:.4f}")
        print(f"  📊 Validation accuracy: {val_acc:.4f}")
        print(f"  📊 Test accuracy: {test_acc:.4f}")
        
        # Save model
        joblib.dump(self.xgb_model, self.models_path / "xgboost_kddi.pkl")
        
        return self.xgb_model, test_acc
    
    def train_neural_network(self):
        """Train Neural Network with hyperparameter tuning."""
        print("\n🧠 Training Neural Network...")
        
        # Define parameter grid
        param_grid = {
            'hidden_layer_sizes': [(100,), (100, 50), (200, 100), (200, 100, 50)],
            'alpha': [0.0001, 0.001, 0.01],
            'learning_rate_init': [0.001, 0.01, 0.1]
        }
        
        # Grid search
        mlp = MLPClassifier(random_state=42, max_iter=1000)
        grid_search = GridSearchCV(mlp, param_grid, cv=5, scoring='accuracy', n_jobs=-1)
        grid_search.fit(self.X_train, self.y_train)
        
        # Best model
        self.mlp_model = grid_search.best_estimator_
        
        # Evaluate
        train_acc = self.mlp_model.score(self.X_train, self.y_train)
        val_acc = self.mlp_model.score(self.X_val, self.y_val)
        test_acc = self.mlp_model.score(self.X_test, self.y_test)
        
        print(f"✅ Neural Network Results:")
        print(f"  🎯 Best params: {grid_search.best_params_}")
        print(f"  📊 Train accuracy: {train_acc:.4f}")
        print(f"  📊 Validation accuracy: {val_acc:.4f}")
        print(f"  📊 Test accuracy: {test_acc:.4f}")
        
        # Save model
        joblib.dump(self.mlp_model, self.models_path / "neural_network_kddi.pkl")
        
        return self.mlp_model, test_acc
    
    def train_svm(self):
        """Train SVM with hyperparameter tuning."""
        print("\n🔧 Training SVM...")
        
        # Use smaller dataset for SVM due to computational complexity
        sample_size = min(5000, len(self.X_train))
        indices = np.random.choice(len(self.X_train), sample_size, replace=False)
        X_train_sample = self.X_train[indices]
        y_train_sample = self.y_train[indices]
        
        # Define parameter grid
        param_grid = {
            'C': [1, 10, 100],
            'gamma': ['scale', 'auto', 0.001, 0.01],
            'kernel': ['rbf', 'linear']
        }
        
        # Grid search
        svm = SVC(random_state=42, probability=True)
        grid_search = GridSearchCV(svm, param_grid, cv=3, scoring='accuracy', n_jobs=-1)
        grid_search.fit(X_train_sample, y_train_sample)
        
        # Best model
        self.svm_model = grid_search.best_estimator_
        
        # Evaluate
        train_acc = self.svm_model.score(self.X_train, self.y_train)
        val_acc = self.svm_model.score(self.X_val, self.y_val)
        test_acc = self.svm_model.score(self.X_test, self.y_test)
        
        print(f"✅ SVM Results:")
        print(f"  🎯 Best params: {grid_search.best_params_}")
        print(f"  📊 Train accuracy: {train_acc:.4f}")
        print(f"  📊 Validation accuracy: {val_acc:.4f}")
        print(f"  📊 Test accuracy: {test_acc:.4f}")
        
        # Save model
        joblib.dump(self.svm_model, self.models_path / "svm_kddi.pkl")
        
        return self.svm_model, test_acc
    
    def train_ensemble(self):
        """Train ensemble of best models."""
        print("\n🎯 Training Ensemble Model...")
        
        # Get predictions from all models
        predictions = []
        
        if hasattr(self, 'rf_model'):
            pred_rf = self.rf_model.predict_proba(self.X_val)
            predictions.append(pred_rf)
        
        if hasattr(self, 'xgb_model'):
            pred_xgb = self.xgb_model.predict_proba(self.X_val)
            predictions.append(pred_xgb)
        
        if hasattr(self, 'mlp_model'):
            pred_mlp = self.mlp_model.predict_proba(self.X_val)
            predictions.append(pred_mlp)
        
        if hasattr(self, 'svm_model'):
            pred_svm = self.svm_model.predict_proba(self.X_val)
            predictions.append(pred_svm)
        
        # Average predictions
        ensemble_pred_proba = np.mean(predictions, axis=0)
        ensemble_pred = np.argmax(ensemble_pred_proba, axis=1)
        
        # Evaluate ensemble
        ensemble_acc = accuracy_score(self.y_val, ensemble_pred)
        
        print(f"✅ Ensemble Results:")
        print(f"  📊 Validation accuracy: {ensemble_acc:.4f}")
        
        # Save ensemble info
        ensemble_info = {
            'models': ['random_forest', 'xgboost', 'neural_network', 'svm'],
            'validation_accuracy': ensemble_acc,
            'ensemble_method': 'average_probability'
        }
        
        joblib.dump(ensemble_info, self.models_path / "ensemble_info.pkl")
        
        return ensemble_info, ensemble_acc
    
    def create_visualizations(self):
        """Create comprehensive visualizations."""
        print("\n📈 Creating visualizations...")
        
        # Create analysis directory
        analysis_dir = Path("data/analysis")
        analysis_dir.mkdir(exist_ok=True)
        
        # Model comparison
        models = []
        accuracies = []
        
        if hasattr(self, 'rf_model'):
            models.append('Random Forest')
            accuracies.append(self.rf_model.score(self.X_test, self.y_test))
        
        if hasattr(self, 'xgb_model'):
            models.append('XGBoost')
            accuracies.append(self.xgb_model.score(self.X_test, self.y_test))
        
        if hasattr(self, 'mlp_model'):
            models.append('Neural Network')
            accuracies.append(self.mlp_model.score(self.X_test, self.y_test))
        
        if hasattr(self, 'svm_model'):
            models.append('SVM')
            accuracies.append(self.svm_model.score(self.X_test, self.y_test))
        
        # Plot model comparison
        plt.figure(figsize=(12, 8))
        bars = plt.bar(models, accuracies, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
        plt.title('Model Performance Comparison (Test Accuracy)', fontsize=16, fontweight='bold')
        plt.xlabel('Models', fontsize=12)
        plt.ylabel('Accuracy', fontsize=12)
        plt.ylim(0, 1)
        
        # Add value labels on bars
        for bar, acc in zip(bars, accuracies):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, 
                    f'{acc:.4f}', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(analysis_dir / "model_comparison.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        # Feature importance (Random Forest)
        if hasattr(self, 'rf_model'):
            feature_importance = self.rf_model.feature_importances_
            feature_names = self.metadata['feature_names']
            
            # Get top 20 features
            top_indices = np.argsort(feature_importance)[-20:]
            top_features = [feature_names[i] for i in top_indices]
            top_importance = feature_importance[top_indices]
            
            plt.figure(figsize=(12, 10))
            bars = plt.barh(range(len(top_features)), top_importance, color='#FF6B6B')
            plt.yticks(range(len(top_features)), top_features)
            plt.xlabel('Feature Importance', fontsize=12)
            plt.title('Top 20 Most Important Features (Random Forest)', fontsize=16, fontweight='bold')
            plt.gca().invert_yaxis()
            
            # Add value labels
            for i, (bar, importance) in enumerate(zip(bars, top_importance)):
                plt.text(bar.get_width() + 0.001, bar.get_y() + bar.get_height()/2, 
                        f'{importance:.4f}', ha='left', va='center', fontsize=10)
            
            plt.tight_layout()
            plt.savefig(analysis_dir / "feature_importance.png", dpi=300, bbox_inches='tight')
            plt.close()
        
        print("✅ Visualizations created!")
    
    def generate_comprehensive_report(self):
        """Generate comprehensive training report."""
        print("\n📋 Generating comprehensive report...")
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'dataset_info': self.metadata['dataset_info'],
            'data_statistics': {
                'n_features': self.metadata['n_features'],
                'n_classes': self.metadata['n_classes'],
                'n_train_samples': len(self.X_train),
                'n_val_samples': len(self.X_val),
                'n_test_samples': len(self.X_test)
            },
            'model_performance': {},
            'best_model': None,
            'best_accuracy': 0
        }
        
        # Collect model performances
        if hasattr(self, 'rf_model'):
            rf_acc = self.rf_model.score(self.X_test, self.y_test)
            report['model_performance']['Random Forest'] = {
                'test_accuracy': rf_acc,
                'model_file': 'random_forest_kddi.pkl'
            }
            if rf_acc > report['best_accuracy']:
                report['best_accuracy'] = rf_acc
                report['best_model'] = 'Random Forest'
        
        if hasattr(self, 'xgb_model'):
            xgb_acc = self.xgb_model.score(self.X_test, self.y_test)
            report['model_performance']['XGBoost'] = {
                'test_accuracy': xgb_acc,
                'model_file': 'xgboost_kddi.pkl'
            }
            if xgb_acc > report['best_accuracy']:
                report['best_accuracy'] = xgb_acc
                report['best_model'] = 'XGBoost'
        
        if hasattr(self, 'mlp_model'):
            mlp_acc = self.mlp_model.score(self.X_test, self.y_test)
            report['model_performance']['Neural Network'] = {
                'test_accuracy': mlp_acc,
                'model_file': 'neural_network_kddi.pkl'
            }
            if mlp_acc > report['best_accuracy']:
                report['best_accuracy'] = mlp_acc
                report['best_model'] = 'Neural Network'
        
        if hasattr(self, 'svm_model'):
            svm_acc = self.svm_model.score(self.X_test, self.y_test)
            report['model_performance']['SVM'] = {
                'test_accuracy': svm_acc,
                'model_file': 'svm_kddi.pkl'
            }
            if svm_acc > report['best_accuracy']:
                report['best_accuracy'] = svm_acc
                report['best_model'] = 'SVM'
        
        # Save report
        joblib.dump(report, self.models_path / "training_report.pkl")
        
        # Print summary
        print("\n" + "=" * 80)
        print("🎯 TRAINING SUMMARY")
        print("=" * 80)
        print(f"📊 Dataset: {report['dataset_info']['source']}")
        print(f"📈 Features: {report['data_statistics']['n_features']}")
        print(f"🏷️ Classes: {report['data_statistics']['n_classes']}")
        print(f"📊 Total samples: {report['data_statistics']['n_train_samples'] + report['data_statistics']['n_val_samples'] + report['data_statistics']['n_test_samples']}")
        print("\n🏆 Model Performance:")
        for model, perf in report['model_performance'].items():
            print(f"  {model}: {perf['test_accuracy']:.4f}")
        print(f"\n🥇 Best Model: {report['best_model']} ({report['best_accuracy']:.4f})")
        print("=" * 80)
        
        return report
    
    def train_all_models(self):
        """Train all models and generate comprehensive results."""
        print("🚀 Starting Advanced KDDI Training Pipeline...")
        
        # Train all models
        self.train_random_forest()
        self.train_xgboost()
        self.train_neural_network()
        self.train_svm()
        
        # Create ensemble
        self.train_ensemble()
        
        # Create visualizations
        self.create_visualizations()
        
        # Generate report
        report = self.generate_comprehensive_report()
        
        print("\n🎉 Advanced KDDI Training Completed Successfully!")
        print(f"📁 Models saved in: {self.models_path}")
        print(f"📊 Analysis saved in: data/analysis/")
        
        return report

if __name__ == "__main__":
    trainer = AdvancedKDDITrainer()
    report = trainer.train_all_models() 