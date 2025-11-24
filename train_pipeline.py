"""
train_pipeline.py
Purpose: Complete training pipeline - runs all 4 steps
Usage: python train_pipeline.py
"""

import sys
import os
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_loader import DataLoader
from data_preprocessor import DataPreprocessor
from feature_engineer import FeatureEngineer
from model_trainer import ModelTrainer


def main():
    """
    Complete training pipeline:
    Step 1: Load data
    Step 2: Preprocess data
    Step 3: Engineer features
    Step 4: Train and evaluate model
    """
    
    print("\n" + "="*80)
    print(" EMPLOYEE RECOMMENDATION SYSTEM - TRAINING PIPELINE")
    print("="*80)
    print(f" Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    try:
        # ============================================================
        # STEP 1: LOAD DATA
        # ============================================================
        print("\n[STEP 1/4] Loading Data...")
        print("-"*80)
        
        loader = DataLoader(data_dir='data')
        raw_datasets = loader.load_all()
        
        print("\n✓ Step 1 Complete: Data loaded successfully")
        
        # ============================================================
        # STEP 2: PREPROCESS DATA
        # ============================================================
        print("\n[STEP 2/4] Preprocessing Data...")
        print("-"*80)
        
        preprocessor = DataPreprocessor()
        cleaned_datasets = preprocessor.preprocess_all(raw_datasets)
        
        # Optional: Save cleaned data
        preprocessor.save_cleaned_data(cleaned_datasets, output_dir='data/cleaned')
        
        print("\n✓ Step 2 Complete: Data preprocessed and saved")
        
        # ============================================================
        # STEP 3: ENGINEER FEATURES
        # ============================================================
        print("\n[STEP 3/4] Engineering Features...")
        print("-"*80)
        
        engineer = FeatureEngineer()
        feature_matrix = engineer.generate_all_features(cleaned_datasets)
        
        # Save artifacts (TF-IDF vectorizer, encodings)
        engineer.save_artifacts(output_dir='models/artifacts')
        
        # Optional: Save feature matrix
        os.makedirs('data/features', exist_ok=True)
        feature_matrix.to_csv('data/features/feature_matrix.csv', index=False)
        
        print(f"\n✓ Step 3 Complete: Generated {feature_matrix.shape[1]-3} features")
        
        # ============================================================
        # STEP 4: TRAIN MODEL
        # ============================================================
        print("\n[STEP 4/4] Training Model...")
        print("-"*80)
        
        trainer = ModelTrainer(output_dir='models')
        metrics = trainer.train(feature_matrix, test_size=0.2)
        
        # Save model
        trainer.save_model(filename='recommender.joblib')
        
        print("\n✓ Step 4 Complete: Model trained and evaluated")
        
        # ============================================================
        # PIPELINE SUMMARY
        # ============================================================
        print("\n" + "="*80)
        print(" PIPELINE COMPLETED SUCCESSFULLY")
        print("="*80)
        
        print("\n📊 Final Results:")
        print(f"  Training samples:   {len(trainer.X_train)}")
        print(f"  Validation samples: {len(trainer.X_val)}")
        print(f"  Total features:     {len(trainer.feature_names)}")
        
        print("\n📈 Model Performance (Validation Set):")
        val_metrics = metrics['validation']
        print(f"  MAE:           {val_metrics['mae']:.4f}")
        print(f"  RMSE:          {val_metrics['rmse']:.4f}")
        print(f"  R²:            {val_metrics['r2']:.4f}")
        print(f"  Accuracy:      {val_metrics['accuracy']:.4f}")
        print(f"  Within-1 Acc:  {val_metrics['within_1_accuracy']:.4f}")
        
        print("\n📁 Output Files:")
        print("  Data:")
        print("    - data/cleaned/          (cleaned datasets)")
        print("    - data/features/         (feature matrix)")
        print("\n  Model:")
        print("    - models/recommender.joblib         (trained model)")
        print("    - models/recommender_features.pkl   (feature names)")
        print("    - models/recommender_card.json      (model metadata)")
        print("    - models/artifacts/                 (TF-IDF, encodings)")
        print("\n  Evaluation:")
        print("    - models/evaluation_report.txt")
        print("    - models/confusion_matrix.png")
        print("    - models/predictions_vs_actual.png")
        print("    - models/residuals.png")
        print("    - models/error_distribution.png")
        print("    - models/feature_importance.png")
        print("    - models/feature_importance.csv")
        
        print("\n🎯 Top 5 Most Important Features:")
        top_features = trainer.get_feature_importance(top_n=5)
        for idx, row in top_features.iterrows():
            print(f"  {row['feature']}: {row['importance']:.2f}")
        
        print("\n" + "="*80)
        print(f" Finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        print("\n✅ Training pipeline completed successfully!")
        print("💡 Next step: Use recommender.py to make predictions on new tasks")
        
        return True
        
    except Exception as e:
        print("\n" + "="*80)
        print(" ❌ PIPELINE FAILED")
        print("="*80)
        print(f"\nError: {str(e)}")
        print("\nPlease check:")
        print("  1. All CSV files are in 'data/' directory")
        print("  2. Required columns exist in each file")
        print("  3. No data corruption or invalid values")
        
        import traceback
        print("\nFull traceback:")
        traceback.print_exc()
        
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)