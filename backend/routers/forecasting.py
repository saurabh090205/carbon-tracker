"""
Forecasting API Router for FastAPI
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import pandas as pd
import logging

from ml.models.predictor import Forecaster, generate_forecast
from ml.models.selector import get_model_comparison, select_best_model
from ml.config import FORECAST_HORIZON

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/forecasting", tags=["forecasting"])


# Response models
class ForecastPoint(BaseModel):
    year: int
    predicted_co2: float


class ForecastResponse(BaseModel):
    model_used: str
    horizon: int
    forecasts: List[ForecastPoint]


class ModelMetrics(BaseModel):
    model_name: str
    RMSE: float
    MAE: float
    MAPE: float


class ModelComparisonResponse(BaseModel):
    models: List[ModelMetrics]
    best_model: str


# Endpoints
@router.get("/health")
async def health_check():
    """Check if forecasting service is healthy"""
    return {
        "status": "healthy",
        "service": "ML Forecasting",
        "version": "1.0.0"
    }


@router.get("/forecast", response_model=ForecastResponse)
async def get_forecast(
    horizon: int = Query(default=FORECAST_HORIZON, ge=1, le=20, description="Forecast horizon in years"),
    model: Optional[str] = Query(default=None, description="Model name (None = best model)")
):
    """
    Generate CO2 emission forecast
    
    Args:
        horizon: Number of years to forecast (1-20)
        model: Model name to use (RandomForest, XGBoost, LightGBM, CatBoost, or None for best)
        
    Returns:
        Forecast data
    """
    try:
        # Generate forecast
        forecast_df = generate_forecast(model_name=model, horizon=horizon)
        
        # Determine which model was used
        model_used = model if model else select_best_model()
        
        # Convert to response format
        forecasts = [
            ForecastPoint(year=int(row['year']), predicted_co2=float(row['predicted_co2']))
            for _, row in forecast_df.iterrows()
        ]
        
        return ForecastResponse(
            model_used=model_used,
            horizon=horizon,
            forecasts=forecasts
        )
    
    except Exception as e:
        logger.error(f"Forecast error: {e}")
        raise HTTPException(status_code=500, detail=f"Forecast generation failed: {str(e)}")


@router.get("/models", response_model=ModelComparisonResponse)
async def get_models():
    """
    Get comparison of all trained models
    
    Returns:
        Model metrics and best model
    """
    try:
        comparison_df = get_model_comparison()
        best_model = select_best_model()
        
        models = [
            ModelMetrics(
                model_name=idx,
                RMSE=float(row['RMSE']),
                MAE=float(row['MAE']),
                MAPE=float(row['MAPE'])
            )
            for idx, row in comparison_df.iterrows()
        ]
        
        return ModelComparisonResponse(
            models=models,
            best_model=best_model
        )
    
    except Exception as e:
        logger.error(f"Model comparison error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get model comparison: {str(e)}")


@router.get("/explain")
async def get_explanation():
    """
    Get model explainability information
    
    Returns:
        Feature importance and SHAP values (placeholder)
    """
    return {
        "message": "Explainability features coming soon",
        "available": ["feature_importance", "shap_values"]
    }


@router.post("/retrain")
async def trigger_retrain():
    """
    Trigger model retraining (admin only)
    
    Returns:
        Status message
    """
    return {
        "message": "Model retraining triggered",
        "status": "queued",
        "note": "This is a placeholder. Implement actual retraining logic."
    }
