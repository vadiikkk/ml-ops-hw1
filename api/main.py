from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
import tempfile
import os
from typing import List
import logging
import json

from .models import (
    TrainRequest, PredictRequest, PredictResponse,
    ModelInfo, StatusResponse, DatasetInfo
)
from .service import ModelService
from utils.logger import setup_logger

logger = setup_logger(__name__)

app = FastAPI(
    title="MLOps HW1 API",
    description="API для тренировки и управления ML моделями",
    version="1.0.0"
)

service = ModelService()


@app.get("/health", response_model=StatusResponse)
async def health_check():
    return StatusResponse(status="healthy", message="Сервис запущен")


@app.get("/models/available", response_model=List[str])
async def get_available_models():
    return service.get_available_model_types()


@app.post("/models/train")
async def train_model(
    model_type: str = Form(...),
    model_name: str = Form(...),
    hyperparameters: str = Form("{}"),
    file: UploadFile = File(...)
):
    try:
        hyperparams = json.loads(hyperparameters) if hyperparameters else {}
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        model_name = service.train_model(
            model_type,
            model_name,
            hyperparams,
            tmp_file_path
        )
        
        os.unlink(tmp_file_path)
        return {"message": f"Модель '{model_name}' успешно обучена", "model_name": model_name}
    except Exception as e:
        logger.error(f"Ошибка обучения: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/models/predict", response_model=PredictResponse)
async def predict(request: PredictRequest):
    try:
        predictions = service.predict(request.model_name, request.data)
        return PredictResponse(predictions=predictions)
    except Exception as e:
        logger.error(f"Ошибка предсказания: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/models", response_model=List[ModelInfo])
async def list_models():
    models = service.list_models()
    return [ModelInfo(**m) for m in models]


@app.get("/models/{model_name}", response_model=ModelInfo)
async def get_model_info(model_name: str):
    info = service.get_model_info(model_name)
    if not info:
        raise HTTPException(status_code=404, detail="Модель не найдена")
    return ModelInfo(**info)


@app.post("/models/{model_name}/retrain")
async def retrain_model(model_name: str, hyperparameters: str = Form("{}"), file: UploadFile = File(...)):
    try:
        hyperparams = json.loads(hyperparameters) if hyperparameters else {}
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        service.retrain_model(model_name, hyperparams, tmp_file_path)
        os.unlink(tmp_file_path)
        return {"message": f"Модель '{model_name}' успешно переобучена"}
    except Exception as e:
        logger.error(f"Ошибка переобучения: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/models/{model_name}")
async def delete_model(model_name: str):
    try:
        service.delete_model(model_name)
        return {"message": f"Модель '{model_name}' успешно удалена"}
    except Exception as e:
        logger.error(f"Ошибка удаления: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/datasets", response_model=List[DatasetInfo])
async def list_datasets():
    datasets = service.list_datasets()
    return [DatasetInfo(**d) for d in datasets]


@app.post("/datasets/upload")
async def upload_dataset(file: UploadFile = File(...), dataset_name: str = Form(None)):
    try:
        if not dataset_name:
            dataset_name = file.filename
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        service.upload_dataset(tmp_file_path, dataset_name)
        os.unlink(tmp_file_path)
        return {"message": f"Датасет '{dataset_name}' успешно загружен"}
    except Exception as e:
        logger.error(f"Ошибка загрузки: {e}")
        raise HTTPException(status_code=500, detail=str(e))
