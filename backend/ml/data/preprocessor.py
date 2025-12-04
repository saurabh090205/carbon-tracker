"""
Data Preprocessor for Time-Series Feature Engineering
"""

import pandas as pd
import numpy as np
from typing import List, Tuple, Optional
from sklearn.preprocessing import StandardScaler
import joblib
import logging

from ml.config import LAG_FEATURES, ROLLING_WINDOWS, GROWTH_RATE_PERIODS

logger = logging.getLogger(__name__)


class TimeSeriesPreprocessor:
    """Handles data cleaning and feature engineering for time-series"""
    
    def __init__(self, target_col: str, date_col: str, feature_cols: List[str]):
        self.target_col = target_col
        self.date_col = date_col
        self.feature_cols = feature_cols
        self.scaler = StandardScaler()
        self.feature_names = []
        
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean dataset: handle missing values, convert dates
        
        Args:
            df: Raw dataframe
            
        Returns:
            Cleaned dataframe
        """
        df = df.copy()
        
        # Convert date column to datetime/period
        if self.date_col:
            try:
                df[self.date_col] = pd.to_datetime(df[self.date_col])
            except:
                # If it's just years, convert to period
                df[self.date_col] = pd.PeriodIndex(df[self.date_col], freq='Y')
        
        # Sort by date
        df = df.sort_values(self.date_col).reset_index(drop=True)
        
        # Handle missing values
        # Interpolate numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].isnull().any():
                df[col] = df[col].interpolate(method='linear', limit_direction='both')
                # Fill remaining with median
                df[col].fillna(df[col].median(), inplace=True)
        
        logger.info(f"✓ Data cleaned: {len(df)} rows")
        return df
    
    def create_lag_features(self, df: pd.DataFrame, lags: List[int] = None) -> pd.DataFrame:
        """
        Create lag features for target variable
        
        Args:
            df: Input dataframe
            lags: List of lag periods
            
        Returns:
            DataFrame with lag features
        """
        if lags is None:
            lags = LAG_FEATURES
        
        df = df.copy()
        for lag in lags:
            col_name = f"{self.target_col}_lag{lag}"
            df[col_name] = df[self.target_col].shift(lag)
            self.feature_names.append(col_name)
        
        logger.info(f"✓ Created {len(lags)} lag features")
        return df
    
    def create_rolling_features(self, df: pd.DataFrame, windows: List[int] = None) -> pd.DataFrame:
        """
        Create rolling mean features
        
        Args:
            df: Input dataframe
            windows: List of window sizes
            
        Returns:
            DataFrame with rolling features
        """
        if windows is None:
            windows = ROLLING_WINDOWS
        
        df = df.copy()
        for window in windows:
            col_name = f"{self.target_col}_rolling{window}"
            df[col_name] = df[self.target_col].rolling(window=window, min_periods=1).mean()
            self.feature_names.append(col_name)
        
        logger.info(f"✓ Created {len(windows)} rolling features")
        return df
    
    def create_growth_rate(self, df: pd.DataFrame, periods: List[int] = None) -> pd.DataFrame:
        """
        Create year-over-year growth rate features
        
        Args:
            df: Input dataframe
            periods: List of periods for growth calculation
            
        Returns:
            DataFrame with growth rate features
        """
        if periods is None:
            periods = GROWTH_RATE_PERIODS
        
        df = df.copy()
        for period in periods:
            col_name = f"{self.target_col}_growth{period}"
            df[col_name] = df[self.target_col].pct_change(periods=period)
            self.feature_names.append(col_name)
        
        logger.info(f"✓ Created {len(periods)} growth rate features")
        return df
    
    def create_per_capita_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create per-capita features if population column exists
        
        Args:
            df: Input dataframe
            
        Returns:
            DataFrame with per-capita features
        """
        df = df.copy()
        
        # Find population column
        pop_col = None
        for col in df.columns:
            if 'population' in col.lower() or 'pop' in col.lower():
                pop_col = col
                break
        
        if pop_col and pop_col in self.feature_cols:
            # Create per-capita CO2
            col_name = f"{self.target_col}_per_capita"
            df[col_name] = df[self.target_col] / (df[pop_col] + 1)  # +1 to avoid division by zero
            self.feature_names.append(col_name)
            logger.info(f"✓ Created per-capita feature using {pop_col}")
        
        return df
    
    def create_date_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create numeric features from date column
        
        Args:
            df: Input dataframe
            
        Returns:
            DataFrame with date features
        """
        df = df.copy()
        if self.date_col and self.date_col in df.columns:
            col_name = 'year_feat'
            # Check if it's datetime-like
            if pd.api.types.is_datetime64_any_dtype(df[self.date_col]):
                df[col_name] = df[self.date_col].dt.year
                self.feature_names.append(col_name)
            # Check if it's Period
            elif isinstance(df[self.date_col].dtype, pd.PeriodDtype):
                df[col_name] = df[self.date_col].dt.year
                self.feature_names.append(col_name)
            # If it's already numeric (shouldn't happen if clean_data converts it, but safety check)
            elif pd.api.types.is_numeric_dtype(df[self.date_col]):
                df[col_name] = df[self.date_col]
                self.feature_names.append(col_name)
                
            logger.info(f"✓ Created date features")
            
        return df

    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply all feature engineering steps
        
        Args:
            df: Cleaned dataframe
            
        Returns:
            DataFrame with engineered features
        """
        logger.info("Starting feature engineering...")
        
        df = self.create_date_features(df)
        df = self.create_lag_features(df)
        df = self.create_rolling_features(df)
        df = self.create_growth_rate(df)
        df = self.create_per_capita_features(df)
        
        # Drop rows with NaN (from lag/rolling features)
        initial_len = len(df)
        df = df.dropna()
        logger.info(f"✓ Dropped {initial_len - len(df)} rows with NaN after feature engineering")
        
        logger.info(f"✓ Feature engineering complete: {len(self.feature_names)} new features")
        return df
    
    def get_feature_matrix(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Get feature matrix (X) and target (y)
        
        Args:
            df: Processed dataframe
            
        Returns:
            Tuple of (X, y)
        """
        # All features: original + engineered
        all_features = self.feature_cols + self.feature_names
        
        X = df[all_features]
        y = df[self.target_col]
        
        return X, y
    
    def fit_scaler(self, X: pd.DataFrame) -> np.ndarray:
        """
        Fit scaler on training data
        
        Args:
            X: Feature matrix
            
        Returns:
            Scaled features
        """
        X_scaled = self.scaler.fit_transform(X)
        logger.info("✓ Scaler fitted")
        return X_scaled
    
    def transform(self, X: pd.DataFrame) -> np.ndarray:
        """
        Transform features using fitted scaler
        
        Args:
            X: Feature matrix
            
        Returns:
            Scaled features
        """
        return self.scaler.transform(X)
    
    def save_scaler(self, path: str):
        """Save fitted scaler"""
        joblib.dump(self.scaler, path)
        logger.info(f"✓ Scaler saved to {path}")
    
    def load_scaler(self, path: str):
        """Load fitted scaler"""
        self.scaler = joblib.load(path)
        logger.info(f"✓ Scaler loaded from {path}")


def preprocess_pipeline(df: pd.DataFrame, target_col: str, date_col: str, 
                       feature_cols: List[str]) -> Tuple[pd.DataFrame, TimeSeriesPreprocessor]:
    """
    Complete preprocessing pipeline
    
    Args:
        df: Raw dataframe
        target_col: Target column name
        date_col: Date column name
        feature_cols: List of feature column names
        
    Returns:
        Tuple of (processed_df, preprocessor)
    """
    preprocessor = TimeSeriesPreprocessor(target_col, date_col, feature_cols)
    
    # Clean data
    df_clean = preprocessor.clean_data(df)
    
    # Engineer features
    df_processed = preprocessor.engineer_features(df_clean)
    
    return df_processed, preprocessor
