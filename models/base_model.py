from abc import ABC, abstractmethod
from typing import Any, Dict
import logging

logger = logging.getLogger(__name__)


class BaseModel(ABC):
    def __init__(self, **kwargs):
        self.params = kwargs
        self.model = None
        self.is_trained = False

    @abstractmethod
    def train(self, X, y):
        pass

    @abstractmethod
    def predict(self, X):
        pass

    @abstractmethod
    def get_hyperparameters(self) -> Dict[str, Any]:
        pass

    @abstractmethod
    def set_hyperparameters(self, params: Dict[str, Any]):
        pass
