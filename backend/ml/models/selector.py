"""
Model Selector - Chooses best performing model
"""

import pandas as pd
import json
import logging
from pathlib import Path

from ml.config import MODELS_DIR

logger = logging.getLogger(__name__)


def select_best_model(metrics_path: Path = MODELS_DIR / "metrics.json") -> str:
    """
    Select best model based on RMSE
    
    Args:
        metrics_path: Path to metrics JSON file
        
    Returns:
        Name of best model
    """
    with open(metrics_path, 'r') as f:
        metrics = json.load(f)
    
    # Find model with lowest RMSE
    best_model = min(metrics.items(), key=lambda x: x[1]['RMSE'])
    
    logger.info(f"✓ Best model: {best_model[0]} (RMSE: {best_model[1]['RMSE']:.4f})")
    
    return best_model[0]


def get_model_comparison() -> pd.DataFrame:
    """
    Get comparison table of all models
    
    Returns:
        DataFrame with model metrics
    """
    metrics_path = MODELS_DIR / "metrics.json"
    
    with open(metrics_path, 'r') as f:
        metrics = json.load(f)
    
    df = pd.DataFrame(metrics).T
    df = df.sort_values('RMSE')
    
    return df
