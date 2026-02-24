import os
import pickle
import pandas as pd
import numpy as np
from typing import Dict, Optional, List, Any
import logging
from models import MODEL_REGISTRY, BaseModel
from utils.storage import S3Storage
from utils.clearml_integration import ClearMLIntegration
from utils.dvc_integration import DVCIntegration
from config import settings

logger = logging.getLogger(__name__)


class ModelService:
    def __init__(self):
        self.models: Dict[str, BaseModel] = {}
        self.model_types: Dict[str, str] = {}
        self.s3_storage = S3Storage()
        self.clearml = ClearMLIntegration()
        self.dvc = DVCIntegration()
        os.makedirs(settings.models_dir, exist_ok=True)

    def get_available_model_types(self) -> List[str]:
        return list(MODEL_REGISTRY.keys())

    def train_model(self, model_type: str, model_name: str, 
                   hyperparameters: Dict, dataset_path: str) -> str:
        if model_type not in MODEL_REGISTRY:
            raise ValueError(f"Неизвестный тип модели: {model_type}")
        
        logger.info(f"Тренировка {model_type} модели '{model_name}' с гиперпараметрами: {hyperparameters}")
        
        df = pd.read_csv(dataset_path)
        X = df.drop(columns=['target']).values if 'target' in df.columns else df.iloc[:, :-1].values
        y = df['target'].values if 'target' in df.columns else df.iloc[:, -1].values
        
        model_class = MODEL_REGISTRY[model_type]
        model = model_class(**hyperparameters)
        model.train(X, y)
        
        self.models[model_name] = model
        self.model_types[model_name] = model_type
        
        try:
            task, clearml_model = self.clearml.start_experiment(model_name, hyperparameters)
        except Exception as e:
            logger.warning(f"ClearML эксперимент не создан, но обучение продолжается: {e}")
            task, clearml_model = None, None
        
        model_path = os.path.join(settings.models_dir, f"{model_name}.pkl")
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
        
        with open(model_path, 'rb') as f:
            model_data = f.read()
        self.s3_storage.save_model(model_name, model_data)
        
        if task is not None:
            self.clearml.upload_model(model_path, model_name)
            self.clearml.finish_experiment()
        
        logger.info(f"Модель '{model_name}' обучена и сохранена")
        return model_name

    def predict(self, model_name: str, data: List[List[float]]) -> List[Any]:
        if model_name not in self.models:
            model_data = self.s3_storage.load_model(model_name)
            if model_data:
                model = pickle.loads(model_data)
                self.models[model_name] = model
                for model_type_key, model_class in MODEL_REGISTRY.items():
                    if isinstance(model, model_class):
                        self.model_types[model_name] = model_type_key
                        break
            else:
                raise ValueError(f"Модель '{model_name}' не найдена")
        
        model = self.models[model_name]
        X = np.array(data)
        
        if len(X) == 0:
            raise ValueError("Данные для предсказания не могут быть пустыми")
        
        expected_features = None
        if hasattr(model, 'scaler') and hasattr(model.scaler, 'n_features_in_'):
            expected_features = model.scaler.n_features_in_
        elif hasattr(model, 'model') and hasattr(model.model, 'n_features_in_'):
            expected_features = model.model.n_features_in_
        
        if expected_features is not None and X.shape[1] != expected_features:
            raise ValueError(
                f"Модель ожидает {expected_features} признаков, но получено {X.shape[1]}. "
                f"Убедитесь, что количество признаков в данных соответствует количеству признаков при обучении."
            )
        
        predictions = model.predict(X)
        logger.info(f"Сделаны предсказания для модели '{model_name}'")
        return predictions

    def get_model_info(self, model_name: str) -> Optional[Dict]:
        if model_name not in self.models:
            model_data = self.s3_storage.load_model(model_name)
            if model_data:
                model = pickle.loads(model_data)
                self.models[model_name] = model
                for model_type_key, model_class in MODEL_REGISTRY.items():
                    if isinstance(model, model_class):
                        self.model_types[model_name] = model_type_key
                        break
            else:
                return None
        
        model = self.models[model_name]
        model_type = self.model_types.get(model_name, type(model).__name__)
        return {
            'name': model_name,
            'model_type': model_type,
            'is_trained': model.is_trained,
            'hyperparameters': model.get_hyperparameters()
        }

    def list_models(self) -> List[Dict]:
        models_info = []
        for name in self.models.keys():
            info = self.get_model_info(name)
            if info:
                models_info.append(info)
        return models_info

    def retrain_model(self, model_name: str, hyperparameters: Dict, dataset_path: str):
        if model_name not in self.models:
            raise ValueError(f"Модель '{model_name}' не найдена")
        
        model = self.models[model_name]
        model.set_hyperparameters(hyperparameters)
        
        df = pd.read_csv(dataset_path)
        X = df.drop(columns=['target']).values if 'target' in df.columns else df.iloc[:, :-1].values
        y = df['target'].values if 'target' in df.columns else df.iloc[:, -1].values
        
        model.train(X, y)
        
        model_path = os.path.join(settings.models_dir, f"{model_name}.pkl")
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
        
        with open(model_path, 'rb') as f:
            model_data = f.read()
        self.s3_storage.save_model(model_name, model_data)
        
        logger.info(f"Модель '{model_name}' переобучена")

    def delete_model(self, model_name: str):
        if model_name in self.models:
            del self.models[model_name]
        if model_name in self.model_types:
            del self.model_types[model_name]
        
        model_path = os.path.join(settings.models_dir, f"{model_name}.pkl")
        if os.path.exists(model_path):
            os.remove(model_path)
        
        self.s3_storage.delete_model(model_name)
        logger.info(f"Модель '{model_name}' удалена")

    def list_datasets(self) -> List[Dict]:
        datasets = self.dvc.list_datasets()
        return [{'name': ds, 'path': None} for ds in datasets]

    def upload_dataset(self, file_path: str, dataset_name: str):
        self.dvc.add_dataset(file_path, dataset_name)
        logger.info(f"Датасет '{dataset_name}' загружен")
