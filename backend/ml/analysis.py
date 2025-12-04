
import pandas as pd
import numpy as np
import shap
import joblib
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

from ml.config import MODELS_DIR, DATA_DIR
from ml.data.loader import load_agrifood_data
from ml.models.selector import select_best_model
from ml.data.preprocessor import preprocess_pipeline

logger = logging.getLogger(__name__)

class AnalysisEngine:
    """
    Engine for advanced analytics, aggregations, and explainability.
    """
    
    def __init__(self):
        self.df = None
        self.target_col = None
        self.date_col = None
        self.feature_cols = None
        self.preprocessor = None
        self.model = None
        self.model_name = None
        self.explainer = None
        self.shap_values = None
        
        self._load_resources()
        
    def _load_resources(self):
        """Load data and model"""
        try:
            # Load data
            self.df, self.target_col, self.date_col, self.feature_cols = load_agrifood_data()
            
            # Load best model
            self.model_name = select_best_model()
            model_path = MODELS_DIR / f"{self.model_name.lower()}_model.pkl"
            
            if model_path.exists():
                self.model = joblib.load(model_path)
                logger.info(f"✓ Loaded model for analysis: {self.model_name}")
            else:
                logger.warning("No trained model found for analysis")
                
        except Exception as e:
            logger.error(f"Error loading resources for analysis: {e}")

    def get_global_summary(self) -> Dict[str, Any]:
        """
        Get global emissions summary over time
        """
        if self.df is None:
            return {}
            
        # Group by year and sum target
        yearly_sum = self.df.groupby(self.date_col)[self.target_col].sum().reset_index()
        yearly_sum = yearly_sum.sort_values(self.date_col)
        
        return {
            "years": yearly_sum[self.date_col].tolist(),
            "total_emissions": yearly_sum[self.target_col].tolist(),
            "growth_rate": yearly_sum[self.target_col].pct_change().fillna(0).tolist()
        }

    def get_rankings(self, year: Optional[int] = None, top_n: int = 10) -> List[Dict[str, Any]]:
        """
        Get top emitting countries for a specific year (or latest)
        """
        if self.df is None:
            return []
            
        if year is None:
            year = self.df[self.date_col].max()
            
        df_year = self.df[self.df[self.date_col] == year].copy()
        
        # Assume 'Area' is the country column. If not, try to detect.
        country_col = 'Area' if 'Area' in df_year.columns else None
        if not country_col:
            # Fallback: look for object columns
            obj_cols = df_year.select_dtypes(include=['object']).columns
            if len(obj_cols) > 0:
                country_col = obj_cols[0]
        
        if not country_col:
            return []
            
        df_sorted = df_year.sort_values(self.target_col, ascending=False).head(top_n)
        
        rankings = []
        for i, row in df_sorted.iterrows():
            rankings.append({
                "rank": i + 1, # This index is from original df, need counter
                "country": row[country_col],
                "value": row[self.target_col],
                "year": int(year)
            })
            
        # Fix ranks
        for idx, item in enumerate(rankings):
            item['rank'] = idx + 1
            
        return rankings

    def get_drivers_analysis(self) -> Dict[str, float]:
        """
        Get feature importance or correlation with target
        """
        if self.df is None:
            return {}
            
        # Calculate correlation of numeric features with target
        numeric_df = self.df.select_dtypes(include=[np.number])
        correlations = numeric_df.corr()[self.target_col].drop(self.target_col)
        
        # Sort by absolute correlation
        sorted_corr = correlations.abs().sort_values(ascending=False).head(10)
        
        # Get original signs
        result = {}
        for idx, val in sorted_corr.items():
            result[str(idx)] = correlations[idx]
            
        return result

    def get_explainability(self, country: Optional[str] = None) -> Dict[str, Any]:
        """
        Compute SHAP values for explainability
        """
        if self.model is None or self.df is None:
            return {"error": "Model or data not available"}
            
        try:
            # 1. Preprocess data to get features
            # We need to run the full pipeline to get lags/rolling features
            # This might be slow for the whole dataset, so we'll do it once or cache it
            
            # Initialize preprocessor if needed
            if self.preprocessor is None:
                self.preprocessor = preprocess_pipeline(self.df, self.target_col, self.date_col, self.feature_cols)[1]
                
            # We need to engineer features on the dataframe
            # preprocess_pipeline returns (df_processed, preprocessor)
            # But we need to make sure we don't drop too many rows if we just want a sample
            # So let's run it on the full df
            
            df_eng = self.preprocessor.engineer_features(self.preprocessor.clean_data(self.df))
            
            # 2. Select sample for SHAP
            latest_year = df_eng[self.date_col].max()
            df_sample = df_eng[df_eng[self.date_col] == latest_year].copy()
            
            if country:
                # Filter by country if 'Area' column exists
                if 'Area' in df_sample.columns:
                    df_sample = df_sample[df_sample['Area'] == country]
            
            if df_sample.empty:
                return {"error": "No data found for explainability"}

            # 3. Prepare X (features only)
            # We need to select only the features the model expects
            # If model has feature_names_in_, use them
            
            X_instance = df_sample.select_dtypes(include=[np.number])
            
            if hasattr(self.model, 'feature_names_in_'):
                # Ensure all columns exist
                missing_cols = set(self.model.feature_names_in_) - set(X_instance.columns)
                if missing_cols:
                    logger.warning(f"Missing columns for SHAP: {missing_cols}")
                    # Add missing cols as 0
                    for col in missing_cols:
                        X_instance[col] = 0
                
                X_instance = X_instance[self.model.feature_names_in_]
            
            # 4. Compute SHAP
            if self.explainer is None:
                # Use a background sample from the engineered data
                background = df_eng.sample(min(100, len(df_eng))).select_dtypes(include=[np.number])
                if hasattr(self.model, 'feature_names_in_'):
                    # Ensure alignment
                    for col in set(self.model.feature_names_in_) - set(background.columns):
                        background[col] = 0
                    background = background[self.model.feature_names_in_]
                
                self.explainer = shap.Explainer(self.model, background)
            
            shap_values = self.explainer(X_instance)
            
            # Summarize
            importances = np.abs(shap_values.values).mean(0)
            feature_names = X_instance.columns.tolist()
            
            shap_summary = dict(zip(feature_names, importances))
            shap_summary = dict(sorted(shap_summary.items(), key=lambda x: x[1], reverse=True)[:10])
            
            return {
                "method": "SHAP",
                "summary": shap_summary,
                "base_value": float(shap_values.base_values[0]) if hasattr(shap_values, 'base_values') else 0
            }
            
        except Exception as e:
            logger.error(f"SHAP calculation failed: {e}")
            import traceback
            traceback.print_exc()
            return {"error": f"SHAP failed: {str(e)}"}

    def get_geo_data(self) -> List[Dict[str, Any]]:
        """
        Get data formatted for Globe/Map visualization
        """
        if self.df is None:
            return []
            
        # We need Country, Year, Value, ISO code (if available)
        # Assuming 'Area' is country.
        # We might need to map Area to ISO3 code for some maps, but react-globe.gl can use names or we can add a mapping.
        
        if 'Area' not in self.df.columns:
            return []
            
        # Return latest year for now, or all years?
        # For animation, we need all years.
        # But sending full dataset might be heavy.
        # Let's send a simplified list: [ { country, year, value, lat, lon (if we had it) } ]
        
        # We don't have lat/lon in the dataset usually.
        # The frontend can map country names to polygons/coordinates.
        
        data = self.df[['Area', self.date_col, self.target_col]].copy()
        data.columns = ['country', 'year', 'value']
        
        # Convert to list of dicts
        return data.to_dict(orient='records')

