"""
Data Loader for Agri-Food CO2 Emission Dataset
Loads data from local CSV file
"""

import pandas as pd
from pathlib import Path
from typing import Tuple, Optional
import logging

from ml.config import DATA_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLoader:
    """Handles dataset loading from local CSV file"""
    
    def __init__(self):
        self.dataset_path = DATA_DIR / "Agrofood_co2_emission.csv"
        self.df = None
    
    def load_data(self, file_path: Optional[str] = None) -> pd.DataFrame:
        """
        Load CSV data from local file
        
        Args:
            file_path: Optional specific file path. If None, uses default
            
        Returns:
            Loaded DataFrame
        """
        if file_path is None:
            file_path = self.dataset_path
        else:
            file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(
                f"Dataset not found at {file_path}. "
                f"Please download from Kaggle and place in {DATA_DIR}"
            )
        
        logger.info(f"Loading data from: {file_path}")
        self.df = pd.read_csv(file_path)
        logger.info(f"✓ Loaded {len(self.df)} rows, {len(self.df.columns)} columns")
        
        return self.df
    
    def get_data_info(self) -> dict:
        """
        Get dataset information
        
        Returns:
            Dictionary with dataset statistics
        """
        if self.df is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        return {
            "shape": self.df.shape,
            "columns": list(self.df.columns),
            "dtypes": self.df.dtypes.to_dict(),
            "missing": self.df.isnull().sum().to_dict(),
            "numeric_cols": list(self.df.select_dtypes(include=['number']).columns),
            "date_cols": self._detect_date_columns(),
            "memory_usage": f"{self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB"
        }
    
    def _detect_date_columns(self) -> list:
        """Detect potential date/year columns"""
        date_cols = []
        for col in self.df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ['year', 'date', 'time', 'period']):
                date_cols.append(col)
        return date_cols
    
    def auto_detect_columns(self) -> Tuple[str, str, list]:
        """
        Auto-detect target, date, and feature columns
        
        Returns:
            Tuple of (target_col, date_col, feature_cols)
        """
        if self.df is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        # Detect target column (CO2-related)
        target_col = None
        for col in self.df.columns:
            col_lower = col.lower()
            if 'co2' in col_lower or 'emission' in col_lower or 'carbon' in col_lower:
                if 'total' in col_lower or 'aggregate' in col_lower or col_lower == 'emissions':
                    target_col = col
                    break
        
        if target_col is None:
            # Fallback: use last numeric column
            numeric_cols = self.df.select_dtypes(include=['number']).columns
            target_col = numeric_cols[-1] if len(numeric_cols) > 0 else None
        
        # Detect date column
        date_cols = self._detect_date_columns()
        date_col = date_cols[0] if date_cols else None
        
        # Feature columns: all numeric except target
        numeric_cols = list(self.df.select_dtypes(include=['number']).columns)
        feature_cols = [col for col in numeric_cols if col != target_col and col != date_col]
        
        logger.info(f"Auto-detected columns:")
        logger.info(f"  Target: {target_col}")
        logger.info(f"  Date: {date_col}")
        logger.info(f"  Features: {len(feature_cols)} columns")
        
        return target_col, date_col, feature_cols


def load_agrifood_data() -> Tuple[pd.DataFrame, str, str, list]:
    """
    Convenience function to load data with auto-detection
    
    Returns:
        Tuple of (dataframe, target_col, date_col, feature_cols)
    """
    loader = DataLoader()
    df = loader.load_data()
    target_col, date_col, feature_cols = loader.auto_detect_columns()
    
    return df, target_col, date_col, feature_cols


if __name__ == "__main__":
    # Test the loader
    df, target, date, features = load_agrifood_data()
    print(f"\nDataset loaded successfully!")
    print(f"Shape: {df.shape}")
    print(f"Target: {target}")
    print(f"Date column: {date}")
    print(f"Features: {len(features)}")
