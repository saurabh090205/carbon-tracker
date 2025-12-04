"""
ML Configuration for Agri-Food CO2 Forecasting
"""

from pathlib import Path

# Paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "saved_models"
PLOTS_DIR = BASE_DIR / "plots"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)
PLOTS_DIR.mkdir(exist_ok=True)

# Dataset configuration
DATASET_NAME = "alessandrolobello/agri-food-co2-emission-dataset-forecasting-ml"

# Target and features
TARGET_COL = None  # Auto-detect CO2 column
DATE_COL = None    # Auto-detect year/date column

# Feature engineering
LAG_FEATURES = [1, 2, 3, 4, 5]
ROLLING_WINDOWS = [3, 5]
GROWTH_RATE_PERIODS = [1]

# Train/val/test split
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

# Model hyperparameters (default ranges for Optuna)
OPTUNA_TRIALS = 50
OPTUNA_TIMEOUT = 300  # 5 minutes per model

# Random Forest
RF_PARAMS = {
    "n_estimators": (50, 300),
    "max_depth": (5, 30),
    "min_samples_split": (2, 20),
    "min_samples_leaf": (1, 10)
}

# XGBoost
XGB_PARAMS = {
    "n_estimators": (50, 300),
    "max_depth": (3, 10),
    "learning_rate": (0.01, 0.3),
    "subsample": (0.6, 1.0)
}

# LightGBM
LGBM_PARAMS = {
    "n_estimators": (50, 300),
    "max_depth": (3, 10),
    "learning_rate": (0.01, 0.3),
    "num_leaves": (20, 100)
}

# CatBoost
CAT_PARAMS = {
    "iterations": (50, 300),
    "depth": (3, 10),
    "learning_rate": (0.01, 0.3)
}

# LSTM
LSTM_CONFIG = {
    "hidden_size": 64,
    "num_layers": 2,
    "dropout": 0.2,
    "learning_rate": 0.001,
    "batch_size": 32,
    "epochs": 100,
    "patience": 10,
    "sequence_length": 10
}

# Forecasting
FORECAST_HORIZON = 10  # years

# Evaluation metrics
METRICS = ["RMSE", "MAE", "MAPE"]

# Random seed
RANDOM_SEED = 42
