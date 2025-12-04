"""
LSTM Model for Time-Series Forecasting (PyTorch)
"""

import torch
import torch.nn as nn
import numpy as np
import pandas as pd
from torch.utils.data import Dataset, DataLoader
from typing import Tuple
import logging
import joblib

from ml.config import LSTM_CONFIG, RANDOM_SEED, MODELS_DIR

logger = logging.getLogger(__name__)
torch.manual_seed(RANDOM_SEED)


class TimeSeriesDataset(Dataset):
    """PyTorch Dataset for time-series sequences"""
    
    def __init__(self, X, y, sequence_length):
        self.X = torch.FloatTensor(X)
        self.y = torch.FloatTensor(y)
        self.seq_len = sequence_length
        
    def __len__(self):
        return len(self.X) - self.seq_len
    
    def __getitem__(self, idx):
        return (
            self.X[idx:idx+self.seq_len],
            self.y[idx+self.seq_len]
        )


class LSTMModel(nn.Module):
    """LSTM Network for regression"""
    
    def __init__(self, input_size, hidden_size, num_layers, dropout):
        super(LSTMModel, self).__init__()
        
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True
        )
        
        self.fc = nn.Linear(hidden_size, 1)
        
    def forward(self, x):
        # LSTM output
        lstm_out, _ = self.lstm(x)
        
        # Take last time step
        last_output = lstm_out[:, -1, :]
        
        # Fully connected layer
        output = self.fc(last_output)
        
        return output.squeeze()


class LSTMTrainer:
    """Trains LSTM model"""
    
    def __init__(self, X_train, y_train, X_val, y_val):
        self.X_train = X_train
        self.y_train = y_train
        self.X_val = X_val
        self.y_val = y_val
        
        self.model = None
        self.scaler_X = None
        self.scaler_y = None
        self.best_loss = float('inf')
        
    def normalize_data(self):
        """Normalize features and target"""
        from sklearn.preprocessing import StandardScaler
        
        self.scaler_X = StandardScaler()
        self.scaler_y = StandardScaler()
        
        X_train_scaled = self.scaler_X.fit_transform(self.X_train)
        X_val_scaled = self.scaler_X.transform(self.X_val)
        
        y_train_scaled = self.scaler_y.fit_transform(self.y_train.values.reshape(-1, 1)).flatten()
        y_val_scaled = self.scaler_y.transform(self.y_val.values.reshape(-1, 1)).flatten()
        
        return X_train_scaled, X_val_scaled, y_train_scaled, y_val_scaled
    
    def train(self):
        """Train LSTM model"""
        logger.info("Training LSTM...")
        
        # Normalize
        X_train_scaled, X_val_scaled, y_train_scaled, y_val_scaled = self.normalize_data()
        
        # Create datasets
        train_dataset = TimeSeriesDataset(X_train_scaled, y_train_scaled, LSTM_CONFIG['sequence_length'])
        val_dataset = TimeSeriesDataset(X_val_scaled, y_val_scaled, LSTM_CONFIG['sequence_length'])
        
        train_loader = DataLoader(train_dataset, batch_size=LSTM_CONFIG['batch_size'], shuffle=False)
        val_loader = DataLoader(val_dataset, batch_size=LSTM_CONFIG['batch_size'], shuffle=False)
        
        # Initialize model
        input_size = X_train_scaled.shape[1]
        self.model = LSTMModel(
            input_size=input_size,
            hidden_size=LSTM_CONFIG['hidden_size'],
            num_layers=LSTM_CONFIG['num_layers'],
            dropout=LSTM_CONFIG['dropout']
        )
        
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=LSTM_CONFIG['learning_rate'])
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=5, factor=0.5)
        
        # Training loop
        patience_counter = 0
        
        for epoch in range(LSTM_CONFIG['epochs']):
            # Train
            self.model.train()
            train_loss = 0
            for X_batch, y_batch in train_loader:
                optimizer.zero_grad()
                y_pred = self.model(X_batch)
                loss = criterion(y_pred, y_batch)
                loss.backward()
                optimizer.step()
                train_loss += loss.item()
            
            train_loss /= len(train_loader)
            
            # Validate
            self.model.eval()
            val_loss = 0
            with torch.no_grad():
                for X_batch, y_batch in val_loader:
                    y_pred = self.model(X_batch)
                    loss = criterion(y_pred, y_batch)
                    val_loss += loss.item()
            
            val_loss /= len(val_loader)
            scheduler.step(val_loss)
            
            # Early stopping
            if val_loss < self.best_loss:
                self.best_loss = val_loss
                patience_counter = 0
                # Save best model
                torch.save(self.model.state_dict(), MODELS_DIR / "lstm_best.pt")
            else:
                patience_counter += 1
            
            if (epoch + 1) % 10 == 0:
                logger.info(f"Epoch {epoch+1}/{LSTM_CONFIG['epochs']} - Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}")
            
            if patience_counter >= LSTM_CONFIG['patience']:
                logger.info(f"Early stopping at epoch {epoch+1}")
                break
        
        # Load best model
        self.model.load_state_dict(torch.load(MODELS_DIR / "lstm_best.pt"))
        
        # Calculate metrics
        self.model.eval()
        with torch.no_grad():
            y_pred_scaled = []
            for X_batch, _ in val_loader:
                pred = self.model(X_batch)
                y_pred_scaled.extend(pred.numpy())
        
        y_pred_scaled = np.array(y_pred_scaled).reshape(-1, 1)
        y_pred = self.scaler_y.inverse_transform(y_pred_scaled).flatten()
        
        # Align with validation set (account for sequence length)
        y_val_aligned = self.y_val.iloc[LSTM_CONFIG['sequence_length']:].values
        
        from ml.models.train_ml import calculate_metrics
        metrics = calculate_metrics(y_val_aligned, y_pred)
        
        logger.info(f"✓ LSTM - RMSE: {metrics['RMSE']:.4f}, MAE: {metrics['MAE']:.4f}")
        
        return self.model, metrics
    
    def save_model(self):
        """Save model and scalers"""
        torch.save(self.model.state_dict(), MODELS_DIR / "lstm_model.pt")
        joblib.dump(self.scaler_X, MODELS_DIR / "lstm_scaler_X.pkl")
        joblib.dump(self.scaler_y, MODELS_DIR / "lstm_scaler_y.pkl")
        
        # Save architecture config
        import json
        config = {
            "input_size": self.X_train.shape[1],
            "hidden_size": LSTM_CONFIG['hidden_size'],
            "num_layers": LSTM_CONFIG['num_layers'],
            "dropout": LSTM_CONFIG['dropout'],
            "sequence_length": LSTM_CONFIG['sequence_length']
        }
        with open(MODELS_DIR / "lstm_config.json", 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info("✓ LSTM model and scalers saved")
