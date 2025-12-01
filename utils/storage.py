import os
import pickle
import boto3
from botocore.client import Config
from typing import Optional
import logging
from config import settings

logger = logging.getLogger(__name__)


class S3Storage:
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            endpoint_url=settings.minio_endpoint,
            aws_access_key_id=settings.minio_access_key,
            aws_secret_access_key=settings.minio_secret_key,
            config=Config(signature_version='s3v4')
        )
        self.bucket = settings.minio_bucket
        self._ensure_bucket()

    def _ensure_bucket(self):
        try:
            self.s3_client.head_bucket(Bucket=self.bucket)
        except:
            self.s3_client.create_bucket(Bucket=self.bucket)
            logger.info(f"Создан бакет {self.bucket}")

    def save_model(self, model_id: str, model_data: bytes):
        key = f"models/{model_id}.pkl"
        self.s3_client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=model_data
        )
        logger.info(f"Сохранена модель {model_id} в S3")

    def load_model(self, model_id: str) -> Optional[bytes]:
        try:
            key = f"models/{model_id}.pkl"
            response = self.s3_client.get_object(Bucket=self.bucket, Key=key)
            return response['Body'].read()
        except Exception as e:
            logger.error(f"Ошибка загрузки модели {model_id}: {e}")
            return None

    def delete_model(self, model_id: str):
        try:
            key = f"models/{model_id}.pkl"
            self.s3_client.delete_object(Bucket=self.bucket, Key=key)
            logger.info(f"Удалена модель {model_id} из S3")
        except Exception as e:
            logger.error(f"Ошибка удаления модели {model_id}: {e}")
