"""
🏀 NBA Predictor class - v3.1
Standardized wrapper to ensure consistent feature scaling and prediction 
between the training pipeline and the FastAPI production server.
"""
import numpy as np
import pandas as pd

class NBAPredictor:
    """Wrapper class for NBA stat prediction with built-in scaling."""
    
    def __init__(self, models, scaler, features):
        """
        Args:
            models (dict): Dictionary containing 'pts', 'reb', and 'ast' sklearn models.
            scaler (StandardScaler): Fitted scaler from the training pipeline.
            features (list): Ordered list of feature names used during training.
        """
        self.models = models
        self.scaler = scaler
        self.features = features
    
    def predict(self, X):
        """
        Predict pts, reb, ast for input features.
        Handles both single-player (dict/Series) and multi-player (DataFrame) inputs.
        """
        # 1. Convert to DataFrame if it's a single record
        if isinstance(X, dict):
            X = pd.DataFrame([X])
        
        # 2. Ensure feature alignment and fill missing values
        if isinstance(X, pd.DataFrame):
            # Reorder columns to match training exactly
            X = X[self.features].fillna(0)
        
        # 3. Ensure X is 2D for the scaler
        if len(X.shape) == 1:
            X = X.reshape(1, -1)
            
        # 4. Apply the training scaler
        X_sc = self.scaler.transform(X)
        
        # 5. Generate predictions across all three models
        try:
            return np.column_stack([
                self.models['pts'].predict(X_sc),
                self.models['reb'].predict(X_sc),
                self.models['ast'].predict(X_sc)
            ])
        except KeyError as e:
            raise ValueError(f"Missing model for stat: {e}. Predictor requires 'pts', 'reb', 'ast'.")