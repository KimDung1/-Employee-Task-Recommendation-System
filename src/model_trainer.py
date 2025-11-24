"""
model_trainer.py
Purpose: Train, evaluate, and report on LightGBM model
Usage: from src.model_trainer import ModelTrainer
"""

import pandas as pd
import numpy as np
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score,
                            confusion_matrix, classification_report, ndcg_score)
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import json
import os
from typing import Dict, Tuple


class ModelTrainer:
    """
    Trains and evaluates LightGBM model for employee recommendation
    """
    
    def __init__(self, output_dir: str = 'models'):
        self.model = None
        self.feature_names = None
        self.metrics = {}
        self.output_dir = output_dir
        self.X_train = None
        self.X_val = None
        self.y_train = None
        self.y_val = None
        self.y_pred_val = None
        
    def train(self, feature_matrix: pd.DataFrame, test_size: float = 0.2) -> Dict:
        """
        Train LightGBM model with full evaluation
        
        Args:
            feature_matrix: Complete feature matrix with target variable
            test_size: Proportion of validation set
            
        Returns:
            Dictionary with training metrics
        """
        print("\n" + "="*60)
        print("MODEL TRAINING & EVALUATION")
        print("="*60)
        
        # Prepare data
        X, y = self._prepare_data(feature_matrix)
        
        # Split data
        self.X_train, self.X_val, self.y_train, self.y_val = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        print(f"\nTraining set: {len(self.X_train)} samples")
        print(f"Validation set: {len(self.X_val)} samples")
        print(f"Target distribution (train): {self.y_train.value_counts().sort_index().to_dict()}")
        
        # Train model
        self.model = self._train_lightgbm()
        
        # Make predictions on both sets
        y_pred_train = self.model.predict(self.X_train)
        self.y_pred_val = self.model.predict(self.X_val)
        
        # Evaluate on both sets
        train_metrics = self._calculate_metrics(self.y_train, y_pred_train, "Training")
        val_metrics = self._calculate_metrics(self.y_val, self.y_pred_val, "Validation")
        
        self.metrics = {
            'train': train_metrics,
            'validation': val_metrics
        }
        
        # Generate comprehensive reports
        self._generate_evaluation_report()
        self._generate_confusion_matrix()
        self._generate_prediction_plots()
        self._generate_feature_importance_plot()
        
        return self.metrics
    
    def _prepare_data(self, feature_matrix: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """Separate features and target"""
        id_cols = ['task_id', 'employee_id']
        target_col = 'relevance_score'
        
        feature_cols = [col for col in feature_matrix.columns 
                       if col not in id_cols + [target_col]]
        
        X = feature_matrix[feature_cols]
        y = feature_matrix[target_col]
        
        self.feature_names = feature_cols
        
        print(f"\nFeature matrix: {X.shape}")
        print(f"Total features: {len(feature_cols)}")
        
        return X, y
    
    def _train_lightgbm(self):
        """Train LightGBM Regressor"""
        params = {
            'objective': 'regression',
            'metric': 'mae',
            'boosting_type': 'gbdt',
            'num_leaves': 31,
            'max_depth': 6,
            'learning_rate': 0.05,
            'n_estimators': 300,
            'min_child_samples': 20,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'reg_alpha': 0.1,
            'reg_lambda': 0.1,
            'random_state': 42,
            'verbose': -1
        }
        
        print("\nTraining LightGBM Regressor...")
        
        model = lgb.LGBMRegressor(**params)
        model.fit(
            self.X_train, self.y_train,
            eval_set=[(self.X_val, self.y_val)],
            callbacks=[
                lgb.early_stopping(stopping_rounds=50, verbose=False),
                lgb.log_evaluation(period=50)
            ]
        )
        
        print(f"✓ Training completed (best iteration: {model.best_iteration_})")
        
        return model
    
    def _calculate_metrics(self, y_true, y_pred, dataset_name: str) -> Dict:
        """Calculate comprehensive metrics"""
        
        # Regression metrics
        mae = mean_absolute_error(y_true, y_pred)
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        r2 = r2_score(y_true, y_pred)
        
        # Classification metrics (rounded predictions)
        y_pred_rounded = np.clip(np.round(y_pred), 1, 5).astype(int)
        accuracy = (y_pred_rounded == y_true).mean()
        
        # Within-1 accuracy (prediction within ±1 of actual)
        within_1 = (np.abs(y_pred_rounded - y_true) <= 1).mean()
        
        metrics = {
            'mae': float(mae),
            'rmse': float(rmse),
            'r2': float(r2),
            'accuracy': float(accuracy),
            'within_1_accuracy': float(within_1),
            'pred_mean': float(y_pred.mean()),
            'pred_std': float(y_pred.std()),
            'pred_min': float(y_pred.min()),
            'pred_max': float(y_pred.max())
        }
        
        print(f"\n{dataset_name} Metrics:")
        print(f"  MAE:      {mae:.4f}")
        print(f"  RMSE:     {rmse:.4f}")
        print(f"  R²:       {r2:.4f}")
        print(f"  Accuracy: {accuracy:.4f}")
        print(f"  Within-1: {within_1:.4f}")
        
        return metrics
    
    def _generate_evaluation_report(self):
        """Generate detailed evaluation report"""
        
        report_path = os.path.join(self.output_dir, 'evaluation_report.txt')
        os.makedirs(self.output_dir, exist_ok=True)
        
        with open(report_path, 'w') as f:
            f.write("="*60 + "\n")
            f.write("MODEL EVALUATION REPORT\n")
            f.write("="*60 + "\n\n")
            
            f.write("MODEL CONFIGURATION\n")
            f.write("-"*60 + "\n")
            f.write(f"Model Type: LightGBM Regressor\n")
            f.write(f"Number of Features: {len(self.feature_names)}\n")
            f.write(f"Training Samples: {len(self.X_train)}\n")
            f.write(f"Validation Samples: {len(self.X_val)}\n")
            f.write(f"Best Iteration: {self.model.best_iteration_}\n\n")
            
            f.write("PERFORMANCE METRICS\n")
            f.write("-"*60 + "\n")
            f.write("Training Set:\n")
            for key, value in self.metrics['train'].items():
                f.write(f"  {key}: {value:.4f}\n")
            
            f.write("\nValidation Set:\n")
            for key, value in self.metrics['validation'].items():
                f.write(f"  {key}: {value:.4f}\n")
            
            # Classification Report
            f.write("\n\nCLASSIFICATION REPORT (Validation Set)\n")
            f.write("-"*60 + "\n")
            y_pred_rounded = np.clip(np.round(self.y_pred_val), 1, 5).astype(int)
            report = classification_report(self.y_val, y_pred_rounded)
            f.write(report)
            
            # Prediction distribution
            f.write("\n\nPREDICTION DISTRIBUTION\n")
            f.write("-"*60 + "\n")
            f.write("Actual (Validation):\n")
            f.write(str(self.y_val.value_counts().sort_index()) + "\n\n")
            f.write("Predicted (Rounded):\n")
            f.write(str(pd.Series(y_pred_rounded).value_counts().sort_index()) + "\n")
            
            # Top features
            f.write("\n\nTOP 20 MOST IMPORTANT FEATURES\n")
            f.write("-"*60 + "\n")
            importance_df = self.get_feature_importance(20)
            f.write(importance_df.to_string(index=False))
        
        print(f"\n✓ Evaluation report saved to {report_path}")
    
    def _generate_confusion_matrix(self):
        """Generate and save confusion matrix"""
        
        y_pred_rounded = np.clip(np.round(self.y_pred_val), 1, 5).astype(int)
        cm = confusion_matrix(self.y_val, y_pred_rounded)
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=range(1, 6), yticklabels=range(1, 6))
        plt.xlabel('Predicted Relevance Score', fontsize=12)
        plt.ylabel('Actual Relevance Score', fontsize=12)
        plt.title('Confusion Matrix - Validation Set', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        cm_path = os.path.join(self.output_dir, 'confusion_matrix.png')
        plt.savefig(cm_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Confusion matrix saved to {cm_path}")
    
    def _generate_prediction_plots(self):
        """Generate prediction analysis plots"""
        
        # 1. Predictions vs Actual
        plt.figure(figsize=(10, 6))
        plt.scatter(self.y_val, self.y_pred_val, alpha=0.5)
        plt.plot([1, 5], [1, 5], 'r--', lw=2, label='Perfect Prediction')
        plt.xlabel('Actual Relevance Score', fontsize=12)
        plt.ylabel('Predicted Relevance Score', fontsize=12)
        plt.title('Predictions vs Actual Values - Validation Set', fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        pred_path = os.path.join(self.output_dir, 'predictions_vs_actual.png')
        plt.savefig(pred_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. Residuals
        residuals = self.y_val - self.y_pred_val
        
        plt.figure(figsize=(10, 6))
        plt.scatter(self.y_pred_val, residuals, alpha=0.5)
        plt.axhline(y=0, color='r', linestyle='--', lw=2)
        plt.xlabel('Predicted Values', fontsize=12)
        plt.ylabel('Residuals (Actual - Predicted)', fontsize=12)
        plt.title('Residual Plot - Validation Set', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        residuals_path = os.path.join(self.output_dir, 'residuals.png')
        plt.savefig(residuals_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        # 3. Error distribution
        plt.figure(figsize=(10, 6))
        plt.hist(residuals, bins=30, edgecolor='black', alpha=0.7)
        plt.xlabel('Residuals', fontsize=12)
        plt.ylabel('Frequency', fontsize=12)
        plt.title('Residual Distribution', fontsize=14, fontweight='bold')
        plt.axvline(x=0, color='r', linestyle='--', lw=2)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        error_dist_path = os.path.join(self.output_dir, 'error_distribution.png')
        plt.savefig(error_dist_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Prediction plots saved to {self.output_dir}/")
    
    def _generate_feature_importance_plot(self):
        """Generate feature importance plot"""
        
        importance_df = self.get_feature_importance(20)
        
        plt.figure(figsize=(10, 8))
        plt.barh(range(len(importance_df)), importance_df['importance'])
        plt.yticks(range(len(importance_df)), importance_df['feature'])
        plt.xlabel('Importance', fontsize=12)
        plt.ylabel('Feature', fontsize=12)
        plt.title('Top 20 Feature Importance', fontsize=14, fontweight='bold')
        plt.gca().invert_yaxis()
        plt.tight_layout()
        
        importance_path = os.path.join(self.output_dir, 'feature_importance.png')
        plt.savefig(importance_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        # Save as CSV
        csv_path = os.path.join(self.output_dir, 'feature_importance.csv')
        importance_df.to_csv(csv_path, index=False)
        
        print(f"✓ Feature importance saved to {self.output_dir}/")
    
    def get_feature_importance(self, top_n: int = 20) -> pd.DataFrame:
        """Get top N most important features"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return importance_df.head(top_n)
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Make predictions on new data"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        return self.model.predict(X)
    
    def save_model(self, filename: str = 'recommender.joblib') -> None:
        """Save trained model and metadata"""
        
        model_path = os.path.join(self.output_dir, filename)
        
        # Save model
        joblib.dump(self.model, model_path)
        
        # Save feature names
        feature_path = model_path.replace('.joblib', '_features.pkl')
        joblib.dump(self.feature_names, feature_path)
        
        # Save model card
        model_card = {
            'model_type': 'LightGBM Regressor',
            'num_features': len(self.feature_names),
            'best_iteration': int(self.model.best_iteration_),
            'metrics': self.metrics
        }
        
        card_path = model_path.replace('.joblib', '_card.json')
        with open(card_path, 'w') as f:
            json.dump(model_card, f, indent=2)
        
        print(f"\n✓ Model saved to {model_path}")
        print(f"✓ Features saved to {feature_path}")
        print(f"✓ Model card saved to {card_path}")
    
    @staticmethod
    def load_model(model_path: str = 'models/recommender.joblib'):
        """Load trained model"""
        model = joblib.load(model_path)
        feature_path = model_path.replace('.joblib', '_features.pkl')
        feature_names = joblib.load(feature_path)
        
        trainer = ModelTrainer(output_dir=os.path.dirname(model_path))
        trainer.model = model
        trainer.feature_names = feature_names
        
        print(f"✓ Model loaded from {model_path}")
        return trainer


# Example usage
if __name__ == "__main__":
    from data_loader import DataLoader
    from data_preprocessor import DataPreprocessor
    from feature_engineer import FeatureEngineer
    
    # Load and prepare data
    loader = DataLoader()
    raw_data = loader.load_all()
    
    preprocessor = DataPreprocessor()
    cleaned_data = preprocessor.preprocess_all(raw_data)
    
    engineer = FeatureEngineer()
    feature_matrix = engineer.generate_all_features(cleaned_data)
    engineer.save_artifacts()
    
    # Train model with full evaluation
    trainer = ModelTrainer(output_dir='models')
    metrics = trainer.train(feature_matrix, test_size=0.2)
    
    # Save model
    trainer.save_model('recommender.joblib')
    
    print("\n" + "="*60)
    print("TRAINING COMPLETE")
    print("="*60)
    print("\nGenerated files:")
    print("  - models/recommender.joblib (trained model)")
    print("  - models/recommender_features.pkl (feature names)")
    print("  - models/recommender_card.json (model metadata)")
    print("  - models/evaluation_report.txt (full report)")
    print("  - models/confusion_matrix.png")
    print("  - models/predictions_vs_actual.png")
    print("  - models/residuals.png")
    print("  - models/error_distribution.png")
    print("  - models/feature_importance.png")
    print("  - models/feature_importance.csv")