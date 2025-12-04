"""
ML Model Training with Optuna Hyperparameter Tuning
Supports: Random Forest, XGBoost, LightGBM, CatBoost
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple, Any
import joblib
import json
import logging
from pathlib import Path

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error
import xgboost as xgb
import lightgbm as lgb
from catboost import CatBoostRegressor
import optuna

from ml.config import (
    MODELS_DIR, OPTUNA_TRIALS, OPTUNA_TIMEOUT, RANDOM_SEED,
    RF_PARAMS, XGB_PARAMS, LGBM_PARAMS, CAT_PARAMS
)

logger = logging.getLogger(__name__)
optuna.logging.set_verbosity(optuna.logging.WARNING)


def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Calculate evaluation metrics"""
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mae = mean_absolute_error(y_true, y_pred)
    mape = np.mean(np.abs((y_true - y_pred) / (y_true + 1e-10))) * 100
    
    return {"RMSE": rmse, "MAE": mae, "MAPE": mape}


class MLModelTrainer:
    """Trains and tunes ML models"""
    
    def __init__(self, X_train, y_train, X_val, y_val):
        self.X_train = X_train
        self.y_train = y_train
        self.X_val = X_val
        self.y_val = y_val
        self.models = {}
        self.best_params = {}
        self.metrics = {}
        
    def train_random_forest(self) -> RandomForestRegressor:
        """Train Random Forest with Optuna tuning"""
        logger.info("Training Random Forest...")
        
        def objective(trial):
            params = {
                'n_estimators': trial.suggest_int('n_estimators', *RF_PARAMS['n_estimators']),
                'max_depth': trial.suggest_int('max_depth', *RF_PARAMS['max_depth']),
                'min_samples_split': trial.suggest_int('min_samples_split', *RF_PARAMS['min_samples_split']),
                'min_samples_leaf': trial.suggest_int('min_samples_leaf', *RF_PARAMS['min_samples_leaf']),
                'random_state': RANDOM_SEED,
                'n_jobs': -1
            }
            
            model = RandomForestRegressor(**params)
            model.fit(self.X_train, self.y_train)
            y_pred = model.predict(self.X_val)
            rmse = np.sqrt(mean_squared_error(self.y_val, y_pred))
            
            return rmse
        
        study = optuna.create_study(direction='minimize')
        study.optimize(objective, n_trials=OPTUNA_TRIALS, timeout=OPTUNA_TIMEOUT, show_progress_bar=False)
        
        # Train final model with best params
        best_params = study.best_params
        best_params['random_state'] = RANDOM_SEED
        best_params['n_jobs'] = -1
        
        model = RandomForestRegressor(**best_params)
        model.fit(self.X_train, self.y_train)
        
        # Evaluate
        y_pred = model.predict(self.X_val)
        metrics = calculate_metrics(self.y_val, y_pred)
        
        self.models['RandomForest'] = model
        self.best_params['RandomForest'] = best_params
        self.metrics['RandomForest'] = metrics
        
        logger.info(f"✓ Random Forest - RMSE: {metrics['RMSE']:.4f}, MAE: {metrics['MAE']:.4f}")
        return model
    
    def train_xgboost(self) -> xgb.XGBRegressor:
        """Train XGBoost with Optuna tuning"""
        logger.info("Training XGBoost...")
        
        def objective(trial):
            params = {
                'n_estimators': trial.suggest_int('n_estimators', *XGB_PARAMS['n_estimators']),
                'max_depth': trial.suggest_int('max_depth', *XGB_PARAMS['max_depth']),
                'learning_rate': trial.suggest_float('learning_rate', *XGB_PARAMS['learning_rate'], log=True),
                'subsample': trial.suggest_float('subsample', *XGB_PARAMS['subsample']),
                'random_state': RANDOM_SEED,
                'n_jobs': -1
            }
            
            model = xgb.XGBRegressor(**params)
            model.fit(self.X_train, self.y_train, eval_set=[(self.X_val, self.y_val)], 
                     verbose=False)
            y_pred = model.predict(self.X_val)
            rmse = np.sqrt(mean_squared_error(self.y_val, y_pred))
            
            return rmse
        
        study = optuna.create_study(direction='minimize')
        study.optimize(objective, n_trials=OPTUNA_TRIALS, timeout=OPTUNA_TIMEOUT, show_progress_bar=False)
        
        best_params = study.best_params
        best_params['random_state'] = RANDOM_SEED
        best_params['n_jobs'] = -1
        
        model = xgb.XGBRegressor(**best_params)
        model.fit(self.X_train, self.y_train, eval_set=[(self.X_val, self.y_val)], verbose=False)
        
        y_pred = model.predict(self.X_val)
        metrics = calculate_metrics(self.y_val, y_pred)
        
        self.models['XGBoost'] = model
        self.best_params['XGBoost'] = best_params
        self.metrics['XGBoost'] = metrics
        
        logger.info(f"✓ XGBoost - RMSE: {metrics['RMSE']:.4f}, MAE: {metrics['MAE']:.4f}")
        return model
    
    def train_lightgbm(self) -> lgb.LGBMRegressor:
        """Train LightGBM with Optuna tuning"""
        logger.info("Training LightGBM...")
        
        def objective(trial):
            params = {
                'n_estimators': trial.suggest_int('n_estimators', *LGBM_PARAMS['n_estimators']),
                'max_depth': trial.suggest_int('max_depth', *LGBM_PARAMS['max_depth']),
                'learning_rate': trial.suggest_float('learning_rate', *LGBM_PARAMS['learning_rate'], log=True),
                'num_leaves': trial.suggest_int('num_leaves', *LGBM_PARAMS['num_leaves']),
                'random_state': RANDOM_SEED,
                'n_jobs': -1,
                'verbose': -1
            }
            
            model = lgb.LGBMRegressor(**params)
            model.fit(self.X_train, self.y_train, eval_set=[(self.X_val, self.y_val)], 
                     callbacks=[lgb.early_stopping(stopping_rounds=10, verbose=False)])
            y_pred = model.predict(self.X_val)
            rmse = np.sqrt(mean_squared_error(self.y_val, y_pred))
            
            return rmse
        
        study = optuna.create_study(direction='minimize')
        study.optimize(objective, n_trials=OPTUNA_TRIALS, timeout=OPTUNA_TIMEOUT, show_progress_bar=False)
        
        best_params = study.best_params
        best_params['random_state'] = RANDOM_SEED
        best_params['n_jobs'] = -1
        best_params['verbose'] = -1
        
        model = lgb.LGBMRegressor(**best_params)
        model.fit(self.X_train, self.y_train, eval_set=[(self.X_val, self.y_val)],
                 callbacks=[lgb.early_stopping(stopping_rounds=10, verbose=False)])
        
        y_pred = model.predict(self.X_val)
        metrics = calculate_metrics(self.y_val, y_pred)
        
        self.models['LightGBM'] = model
        self.best_params['LightGBM'] = best_params
        self.metrics['LightGBM'] = metrics
        
        logger.info(f"✓ LightGBM - RMSE: {metrics['RMSE']:.4f}, MAE: {metrics['MAE']:.4f}")
        return model
    
    def train_catboost(self) -> CatBoostRegressor:
        """Train CatBoost with Optuna tuning"""
        logger.info("Training CatBoost...")
        
        def objective(trial):
            params = {
                'iterations': trial.suggest_int('iterations', *CAT_PARAMS['iterations']),
                'depth': trial.suggest_int('depth', *CAT_PARAMS['depth']),
                'learning_rate': trial.suggest_float('learning_rate', *CAT_PARAMS['learning_rate'], log=True),
                'random_state': RANDOM_SEED,
                'verbose': False
            }
            
            model = CatBoostRegressor(**params)
            model.fit(self.X_train, self.y_train, eval_set=(self.X_val, self.y_val), 
                     early_stopping_rounds=10, verbose=False)
            y_pred = model.predict(self.X_val)
            rmse = np.sqrt(mean_squared_error(self.y_val, y_pred))
            
            return rmse
        
        study = optuna.create_study(direction='minimize')
        study.optimize(objective, n_trials=OPTUNA_TRIALS, timeout=OPTUNA_TIMEOUT, show_progress_bar=False)
        
        best_params = study.best_params
        best_params['random_state'] = RANDOM_SEED
        best_params['verbose'] = False
        
        model = CatBoostRegressor(**best_params)
        model.fit(self.X_train, self.y_train, eval_set=(self.X_val, self.y_val),
                 early_stopping_rounds=10, verbose=False)
        
        y_pred = model.predict(self.X_val)
        metrics = calculate_metrics(self.y_val, y_pred)
        
        self.models['CatBoost'] = model
        self.best_params['CatBoost'] = best_params
        self.metrics['CatBoost'] = metrics
        
        logger.info(f"✓ CatBoost - RMSE: {metrics['RMSE']:.4f}, MAE: {metrics['MAE']:.4f}")
        return model
    
    def train_all(self):
        """Train all ML models"""
        logger.info("=" * 50)
        logger.info("Training all ML models...")
        logger.info("=" * 50)
        
        self.train_random_forest()
        self.train_xgboost()
        self.train_lightgbm()
        self.train_catboost()
        
        logger.info("=" * 50)
        logger.info("✓ All models trained successfully!")
        logger.info("=" * 50)
    
    def save_models(self):
        """Save all trained models"""
        MODELS_DIR.mkdir(exist_ok=True)
        
        for name, model in self.models.items():
            model_path = MODELS_DIR / f"{name.lower()}_model.pkl"
            joblib.dump(model, model_path)
            logger.info(f"✓ Saved {name} to {model_path}")
        
        # Save best params
        params_path = MODELS_DIR / "best_params.json"
        with open(params_path, 'w') as f:
            json.dump(self.best_params, f, indent=2)
        
        # Save metrics
        metrics_path = MODELS_DIR / "metrics.json"
        with open(metrics_path, 'w') as f:
            json.dump(self.metrics, f, indent=2)
        
        logger.info(f"✓ Saved hyperparameters and metrics")
    
    def get_metrics_df(self) -> pd.DataFrame:
        """Get metrics as DataFrame"""
        return pd.DataFrame(self.metrics).T
