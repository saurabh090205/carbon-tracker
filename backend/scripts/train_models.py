"""
Complete ML Training Pipeline Script
Downloads data, trains all models, saves results
"""

import sys
import logging
from pathlib import Path
import os

# Add backend directory to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))
os.chdir(backend_dir)

# Now import ML modules
from ml.data.loader import load_agrifood_data
from ml.data.preprocessor import preprocess_pipeline
from ml.data.splitter import split_time_series
from ml.models.train_ml import MLModelTrainer
from ml.models.train_dl import LSTMTrainer
from ml.config import MODELS_DIR
import joblib
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def main():
    """Main training pipeline"""
    
    logger.info("=" * 70)
    logger.info("AGRI-FOOD CO2 FORECASTING - MODEL TRAINING PIPELINE")
    logger.info("=" * 70)
    
    # Step 1: Load data
    logger.info("\n[1/6] Loading dataset from KaggleHub...")
    df, target_col, date_col, feature_cols = load_agrifood_data()
    
    # Step 2: Preprocess and engineer features
    logger.info("\n[2/6] Preprocessing and feature engineering...")
    df_processed, preprocessor = preprocess_pipeline(df, target_col, date_col, feature_cols)
    
    # Step 3: Get feature matrix
    logger.info("\n[3/6] Creating feature matrix...")
    X, y = preprocessor.get_feature_matrix(df_processed)
    
    # Step 4: Split data
    logger.info("\n[4/6] Splitting data chronologically...")
    X_train, X_val, X_test, y_train, y_val, y_test = split_time_series(X, y)
    
    # Step 5: Train ML models
    logger.info("\n[5/6] Training ML models...")
    ml_trainer = MLModelTrainer(X_train, y_train, X_val, y_val)
    ml_trainer.train_all()
    ml_trainer.save_models()
    
    # Print metrics
    logger.info("\n" + "=" * 70)
    logger.info("ML MODEL COMPARISON")
    logger.info("=" * 70)
    print(ml_trainer.get_metrics_df())
    
    # Step 6: Train LSTM
    logger.info("\n[6/6] Training LSTM model...")
    lstm_trainer = LSTMTrainer(X_train, y_train, X_val, y_val)
    lstm_model, lstm_metrics = lstm_trainer.train()
    lstm_trainer.save_model()
    
    # Save preprocessor and feature names
    logger.info("\nSaving preprocessor and configuration...")
    # preprocessor.save_scaler(MODELS_DIR / "scaler.pkl")
    
    all_features = feature_cols + preprocessor.feature_names
    with open(MODELS_DIR / "feature_names.json", 'w') as f:
        json.dump(all_features, f, indent=2)
    
    # Save column info
    with open(MODELS_DIR / "column_info.json", 'w') as f:
        json.dump({
            "target_col": target_col,
            "date_col": date_col,
            "feature_cols": feature_cols,
            "engineered_features": preprocessor.feature_names
        }, f, indent=2)
    
    logger.info("\n" + "=" * 70)
    logger.info("✓ TRAINING COMPLETE!")
    logger.info("=" * 70)
    logger.info(f"Models saved to: {MODELS_DIR}")
    logger.info("\nNext steps:")
    logger.info("1. Start the backend: uvicorn main:app --reload")
    logger.info("2. Test API: http://localhost:8000/forecasting/health")
    logger.info("3. Get forecast: http://localhost:8000/forecasting/forecast?horizon=10")
    logger.info("=" * 70)


if __name__ == "__main__":
    main()
