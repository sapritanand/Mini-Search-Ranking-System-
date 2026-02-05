"""LightGBM ranker with position bias correction"""
import lightgbm as lgb
import numpy as np
from typing import List, Dict

class LightGBMRanker:
    def __init__(self):
        self.model = None
        self.feature_names = None
        
        # Position bias propensities
        self.propensities = {i: 1.0 / (1 + 0.3 * (i - 1)) for i in range(1, 21)}
    
    def get_weight(self, position: int) -> float:
        """Get position bias weight"""
        return 1.0 / self.propensities.get(position, 0.01)
    
    def train(self, X: np.ndarray, y: np.ndarray, positions: np.ndarray, queries: np.ndarray):
        """Train the ranker with position bias weighting"""
        # Compute sample weights
        weights = np.array([self.get_weight(p) for p in positions])
        
        # Get query groups
        unique_queries, query_counts = np.unique(queries, return_counts=True)
        
        # Create dataset
        train_data = lgb.Dataset(X, label=y, group=query_counts, weight=weights)
        
        # Train
        params = {
            'objective': 'lambdarank',
            'metric': 'ndcg',
            'ndcg_eval_at': [10],
            'learning_rate': 0.05,
            'num_leaves': 31,
            'min_data_in_leaf': 20,
            'verbose': -1
        }
        
        print("Training LightGBM ranker...")
        self.model = lgb.train(params, train_data, num_boost_round=100)
        print("✓ Training complete")
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict scores"""
        return self.model.predict(X)
    
    def save(self, path: str):
        """Save model"""
        self.model.save_model(path)
    
    def load(self, path: str):
        """Load model"""
        self.model = lgb.Booster(model_file=path)
