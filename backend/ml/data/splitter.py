"""
Train/Val/Test Splitter for Time-Series Data
"""

import pandas as pd
import numpy as np
from typing import Tuple
import logging

from ml.config import TRAIN_RATIO, VAL_RATIO, TEST_RATIO

logger = logging.getLogger(__name__)


def split_time_series(X: pd.DataFrame, y: pd.Series, 
                      train_ratio: float = TRAIN_RATIO,
                      val_ratio: float = VAL_RATIO,
                      test_ratio: float = TEST_RATIO) -> Tuple:
    """
    Split time-series data chronologically
    
    Args:
        X: Feature matrix
        y: Target variable
        train_ratio: Training set ratio
        val_ratio: Validation set ratio
        test_ratio: Test set ratio
        
    Returns:
        Tuple of (X_train, X_val, X_test, y_train, y_val, y_test)
    """
    assert abs(train_ratio + val_ratio + test_ratio - 1.0) < 0.01, "Ratios must sum to 1"
    
    n = len(X)
    train_end = int(n * train_ratio)
    val_end = int(n * (train_ratio + val_ratio))
    
    X_train = X.iloc[:train_end]
    X_val = X.iloc[train_end:val_end]
    X_test = X.iloc[val_end:]
    
    y_train = y.iloc[:train_end]
    y_val = y.iloc[train_end:val_end]
    y_test = y.iloc[val_end:]
    
    logger.info(f"✓ Data split:")
    logger.info(f"  Train: {len(X_train)} samples ({train_ratio*100:.0f}%)")
    logger.info(f"  Val:   {len(X_val)} samples ({val_ratio*100:.0f}%)")
    logger.info(f"  Test:  {len(X_test)} samples ({test_ratio*100:.0f}%)")
    
    return X_train, X_val, X_test, y_train, y_val, y_test
