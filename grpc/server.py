import grpc
from concurrent import futures
import json
import tempfile
import os
import logging

from grpc_generated import ml_service_pb2, ml_service_pb2_grpc
from api.service import ModelService
from utils.logger import setup_logger
from config import settings

logger = setup_logger(__name__)


class MLServiceServicer(ml_service_pb2_grpc.MLServiceServicer):
    def __init__(self):
        self.service = ModelService()

    def HealthCheck(self, request, context):
        logger.info("Запрос на проверку здоровья")
        return ml_service_pb2.HealthResponse(
            status="healthy",
            message="Сервис запущен"
        )

    def GetAvailableModels(self, request, context):
        logger.info("Запрос на получение доступных моделей")
        models = self.service.get_available_model_types()
        return ml_service_pb2.AvailableModelsResponse(model_types=models)

    def TrainModel(self, request, context):
        try:
            logger.info(f"Тренировка модели {request.model_name} типа {request.model_type}")
            hyperparameters = json.loads(request.hyperparameters_json) if request.hyperparameters_json else {}
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.csv', mode='wb') as tmp_file:
                tmp_file.write(request.dataset)
                tmp_file_path = tmp_file.name
            
            model_name = self.service.train_model(
                request.model_type,
                request.model_name,
                hyperparameters,
                tmp_file_path
            )
            
            os.unlink(tmp_file_path)
            return ml_service_pb2.TrainResponse(
                message=f"Модель '{model_name}' успешно обучена",
                model_name=model_name
            )
        except Exception as e:
            logger.error(f"Ошибка обучения: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return ml_service_pb2.TrainResponse()

    def Predict(self, request, context):
        try:
            logger.info(f"Запрос на предсказание для модели {request.model_name}")
            data = [[f.features[i] for i in range(len(f.features))] for f in request.data]
            predictions = self.service.predict(request.model_name, data)
            return ml_service_pb2.PredictResponse(
                predictions=[str(p) for p in predictions]
            )
        except Exception as e:
            logger.error(f"Ошибка предсказания: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return ml_service_pb2.PredictResponse()

    def ListModels(self, request, context):
        logger.info("Запрос на получение списка моделей")
        models = self.service.list_models()
        model_responses = []
        for m in models:
            model_responses.append(ml_service_pb2.ModelInfoResponse(
                name=m['name'],
                model_type=m['model_type'],
                is_trained=m['is_trained'],
                hyperparameters_json=json.dumps(m['hyperparameters'])
            ))
        return ml_service_pb2.ListModelsResponse(models=model_responses)

    def GetModelInfo(self, request, context):
        try:
            logger.info(f"Запрос на получение информации о модели {request.model_name}")
            info = self.service.get_model_info(request.model_name)
            if not info:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details("Модель не найдена")
                return ml_service_pb2.ModelInfoResponse()
            
            return ml_service_pb2.ModelInfoResponse(
                name=info['name'],
                model_type=info['model_type'],
                is_trained=info['is_trained'],
                hyperparameters_json=json.dumps(info['hyperparameters'])
            )
        except Exception as e:
            logger.error(f"Ошибка получения информации о модели: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return ml_service_pb2.ModelInfoResponse()

    def RetrainModel(self, request, context):
        try:
            logger.info(f"Retraining model {request.model_name}")
            hyperparameters = json.loads(request.hyperparameters_json) if request.hyperparameters_json else {}
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.csv', mode='wb') as tmp_file:
                tmp_file.write(request.dataset)
                tmp_file_path = tmp_file.name
            
            self.service.retrain_model(request.model_name, hyperparameters, tmp_file_path)
            os.unlink(tmp_file_path)
            return ml_service_pb2.RetrainResponse(
                message=f"Модель '{request.model_name}' успешно переобучена"
            )
        except Exception as e:
            logger.error(f"Ошибка переобучения: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return ml_service_pb2.RetrainResponse()

    def DeleteModel(self, request, context):
        try:
            logger.info(f"Удаление модели {request.model_name}")
            self.service.delete_model(request.model_name)
            return ml_service_pb2.DeleteModelResponse(
                message=f"Модель '{request.model_name}' успешно удалена"
            )
        except Exception as e:
            logger.error(f"Ошибка удаления: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return ml_service_pb2.DeleteModelResponse()

    def ListDatasets(self, request, context):
        logger.info("Запрос на получение списка датасетов")
        datasets = self.service.list_datasets()
        dataset_responses = [
            ml_service_pb2.DatasetInfo(name=d['name'], path=d.get('path', ''))
            for d in datasets
        ]
        return ml_service_pb2.ListDatasetsResponse(datasets=dataset_responses)

    def UploadDataset(self, request, context):
        try:
            logger.info(f"Загрузка датасета {request.dataset_name}")
            with tempfile.NamedTemporaryFile(delete=False, suffix='.csv', mode='wb') as tmp_file:
                tmp_file.write(request.dataset)
                tmp_file_path = tmp_file.name
            
            self.service.upload_dataset(tmp_file_path, request.dataset_name)
            os.unlink(tmp_file_path)
            return ml_service_pb2.UploadDatasetResponse(
                message=f"Датасет '{request.dataset_name}' успешно загружен"
            )
        except Exception as e:
            logger.error(f"Ошибка загрузки: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return ml_service_pb2.UploadDatasetResponse()


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    ml_service_pb2_grpc.add_MLServiceServicer_to_server(
        MLServiceServicer(), server
    )
    server.add_insecure_port(f'[::]:{settings.grpc_port}')
    server.start()
    logger.info(f"gRPC сервер запущен на порте {settings.grpc_port}")
    server.wait_for_termination()


if __name__ == '__main__':
    serve()
