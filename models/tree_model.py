from sklearn.ensemble import RandomForestClassifier
import numpy as np
from typing import Any, Dict
from .base_model import BaseModel
import logging

logger = logging.getLogger(__name__)


class TreeModel(BaseModel):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        default_params = {
            'n_estimators': 100,
            'max_depth': 10,
            'min_samples_split': 2,
            'min_samples_leaf': 1,
            'random_state': 42
        }
        default_params.update(kwargs)
        self.model = RandomForestClassifier(**default_params)
        self.params = default_params

    def train(self, X, y):
        logger.info(f"Training TreeModel with params: {self.params}")
        self.model.fit(X, y)
        self.is_trained = True
        logger.info("TreeModel training completed")

    def predict(self, X):
        if not self.is_trained:
            raise ValueError("Model is not trained")
        return self.model.predict(X).tolist()

    def predict_proba(self, X):
        if not self.is_trained:
            raise ValueError("Model is not trained")
        return self.model.predict_proba(X).tolist()

    def get_hyperparameters(self) -> Dict[str, Any]:
        return self.params.copy()

    def set_hyperparameters(self, params: Dict[str, Any]):
        valid_params = ['n_estimators', 'max_depth', 'min_samples_split', 
                       'min_samples_leaf', 'random_state']
        for key, value in params.items():
            if key in valid_params:
                self.params[key] = value
        self.model = RandomForestClassifier(**self.params)
        self.is_trained = False
