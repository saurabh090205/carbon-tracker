
import sys
import logging
from pathlib import Path
import os
import pandas as pd

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))
os.chdir(backend_dir)

from ml.models.predictor import generate_forecast
from ml.data.loader import load_agrifood_data

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def verify_fixes():
    logger.info("Verifying ML fixes...")
    
    try:
        # 1. Test Data Loading
        logger.info("Testing data loading...")
        df, target, date, features = load_agrifood_data()
        logger.info(f"Data loaded: {len(df)} rows")
        
        # 2. Test Forecasting
        logger.info("Testing forecast generation...")
        # We need a trained model for this. If no model exists, this might fail.
        # But we can check if models exist first.
        from ml.config import MODELS_DIR
        if not (MODELS_DIR / "randomforest_model.pkl").exists():
            logger.warning("No trained models found. Skipping forecast verification.")
            logger.info("Please run 'python scripts/train_models.py' first.")
            return
            
        forecast = generate_forecast(horizon=5)
        print("\nForecast Result:")
        print(forecast)
        
        if forecast.empty:
            logger.error("Forecast is empty!")
        elif forecast['predicted_co2'].iloc[0] == 0 and forecast['predicted_co2'].iloc[-1] == 0:
             logger.error("Forecast returned zeros (placeholder)!")
        else:
            logger.info("Forecast looks valid (non-zero values).")
            
    except Exception as e:
        logger.error(f"Verification failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    verify_fixes()
