from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import numpy as np
from typing import Any, Dict
from .base_model import BaseModel
import logging

logger = logging.getLogger(__name__)


class LinearModel(BaseModel):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        default_params = {
            'C': 1.0,
            'max_iter': 1000,
            'solver': 'lbfgs',
            'random_state': 42
        }
        default_params.update(kwargs)
        self.model = LogisticRegression(**default_params)
        self.scaler = StandardScaler()
        self.params = default_params

    def train(self, X, y):
        logger.info(f"Training LinearModel with params: {self.params}")
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        self.is_trained = True
        logger.info("LinearModel training completed")

    def predict(self, X):
        if not self.is_trained:
            raise ValueError("Model is not trained")
        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled).tolist()

    def predict_proba(self, X):
        if not self.is_trained:
            raise ValueError("Model is not trained")
        X_scaled = self.scaler.transform(X)
        return self.model.predict_proba(X_scaled).tolist()

    def get_hyperparameters(self) -> Dict[str, Any]:
        return self.params.copy()

    def set_hyperparameters(self, params: Dict[str, Any]):
        valid_params = ['C', 'max_iter', 'solver', 'random_state']
        for key, value in params.items():
            if key in valid_params:
                self.params[key] = value
        self.model = LogisticRegression(**self.params)
        self.is_trained = False
