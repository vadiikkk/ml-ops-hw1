from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class TrainRequest(BaseModel):
    model_type: str
    model_name: str
    hyperparameters: Dict[str, Any] = {}


class PredictRequest(BaseModel):
    model_name: str
    data: List[List[float]]


class PredictResponse(BaseModel):
    predictions: List[Any]


class ModelInfo(BaseModel):
    name: str
    model_type: str
    is_trained: bool
    hyperparameters: Dict[str, Any]


class StatusResponse(BaseModel):
    status: str
    message: str


class DatasetInfo(BaseModel):
    name: str
    path: Optional[str] = None
