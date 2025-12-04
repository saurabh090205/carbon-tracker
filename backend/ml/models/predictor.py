"""
Predictor - Loads trained models and makes forecasts
"""

import pandas as pd
import numpy as np
import joblib
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

from ml.config import MODELS_DIR, FORECAST_HORIZON
from ml.models.selector import select_best_model
from ml.data.loader import load_agrifood_data
from ml.data.preprocessor import preprocess_pipeline, TimeSeriesPreprocessor

logger = logging.getLogger(__name__)


class Forecaster:
    """Handles model loading and forecasting"""
    
    def __init__(self, model_name: str = None):
        """
        Initialize forecaster
        
        Args:
            model_name: Name of model to use. If None, uses best model
        """
        if model_name is None:
            model_name = select_best_model()
        
        self.model_name = model_name
        self.model = None
        self.scaler = None
        self.feature_names = None
        self.column_info = None
        
        self.load_model()
    
    def load_model(self):
        """Load trained model, scaler, and configuration"""
        model_path = MODELS_DIR / f"{self.model_name.lower()}_model.pkl"
        
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        self.model = joblib.load(model_path)
        logger.info(f"✓ Loaded model: {self.model_name}")
        
        # Load scaler if exists
        scaler_path = MODELS_DIR / "scaler.pkl"
        if scaler_path.exists():
            self.scaler = joblib.load(scaler_path)
            logger.info("✓ Loaded scaler")
        
        # Load feature names
        features_path = MODELS_DIR / "feature_names.json"
        if features_path.exists():
            with open(features_path, 'r') as f:
                self.feature_names = json.load(f)
                
        # Load column info
        col_info_path = MODELS_DIR / "column_info.json"
        if col_info_path.exists():
            with open(col_info_path, 'r') as f:
                self.column_info = json.load(f)
    
    def forecast(self, historical_data: pd.DataFrame, horizon: int = FORECAST_HORIZON) -> pd.DataFrame:
        """
        Generate forecast for next N years using recursive strategy
        
        Args:
            historical_data: DataFrame containing historical data
            horizon: Number of years to forecast
            
        Returns:
            DataFrame with forecasted values
        """
        logger.info(f"Generating {horizon}-year forecast with {self.model_name}...")
        
        if self.column_info is None:
            raise ValueError("Column info not found. Cannot perform feature engineering.")
            
        target_col = self.column_info['target_col']
        date_col = self.column_info['date_col']
        feature_cols = self.column_info['feature_cols']
        
        # Initialize preprocessor
        preprocessor = TimeSeriesPreprocessor(target_col, date_col, feature_cols)
        
        # Work with a copy of the data
        current_data = historical_data.copy()
        
        # Ensure date column is properly typed for incrementing
        if pd.api.types.is_numeric_dtype(current_data[date_col]):
            last_year = int(current_data[date_col].max())
        else:
            # Assume it's a year if not numeric, or try to parse
            try:
                last_year = int(current_data[date_col].max())
            except:
                # Fallback for datetime/period - simplify to year for now
                # This might need more robust handling depending on date format
                last_year = 2023 
        
        forecasts = []
        
        for i in range(horizon):
            next_year = last_year + i + 1
            
            # 1. Engineer features on current history
            # We need to re-run the pipeline to generate lags/rolling means for the *next* step
            # The preprocessor expects the full dataframe to generate features for the last row
            
            # Clean and engineer
            df_clean = preprocessor.clean_data(current_data)
            df_eng = preprocessor.engineer_features(df_clean)
            
            # Get the last row (most recent data point)
            last_row = df_eng.iloc[[-1]].copy()
            
            # 2. Prepare features for prediction
            X = last_row[self.feature_names]
            
            # Scale if scaler exists
            if self.scaler:
                X_scaled = self.scaler.transform(X)
            else:
                X_scaled = X.values
            
            # 3. Predict
            y_pred = self.model.predict(X_scaled)[0]
            y_pred = float(y_pred)
            
            # 4. Append prediction to history for next iteration
            # We need to create a new row with the predicted target and next year
            # For other feature columns (exogenous variables), we might need to assume constant or trend
            # For simplicity, we'll carry forward the last known values for exogenous features
            
            new_row = current_data.iloc[[-1]].copy()
            new_row[date_col] = next_year
            new_row[target_col] = y_pred
            
            # Append to current_data
            current_data = pd.concat([current_data, new_row], ignore_index=True)
            
            forecasts.append({
                'year': next_year,
                'predicted_co2': y_pred
            })
            
        forecast_df = pd.DataFrame(forecasts)
        logger.info(f"✓ Forecast complete")
        
        return forecast_df
    
    def predict_single(self, features: Dict[str, float]) -> float:
        """
        Make single prediction
        
        Args:
            features: Dictionary of feature values
            
        Returns:
            Predicted CO2 value
        """
        X = pd.DataFrame([features])
        
        # Ensure all expected features are present (fill missing with 0)
        if self.feature_names:
            for col in self.feature_names:
                if col not in X.columns:
                    X[col] = 0
            X = X[self.feature_names]
        
        if self.scaler:
            X_scaled = self.scaler.transform(X)
        else:
            X_scaled = X.values
        
        prediction = self.model.predict(X_scaled)[0]
        
        return float(prediction)


def generate_forecast(model_name: str = None, horizon: int = FORECAST_HORIZON) -> pd.DataFrame:
    """
    Convenience function to generate forecast
    
    Args:
        model_name: Model to use (None = best model)
        horizon: Forecast horizon in years
        
    Returns:
        Forecast DataFrame
    """
    try:
        # 1. Load real data
        df, target_col, date_col, feature_cols = load_agrifood_data()
        
        # 2. Initialize Forecaster
        forecaster = Forecaster(model_name)
        
        # 3. Generate forecast using historical data
        forecast_df = forecaster.forecast(df, horizon)
        
        return forecast_df
        
    except Exception as e:
        logger.error(f"Error generating forecast: {str(e)}")
        # Return empty DataFrame with error indication or re-raise
        raise e
