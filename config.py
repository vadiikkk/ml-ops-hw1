from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    grpc_port: int = 50051
    
    minio_endpoint: str = "http://minio-service:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "models"
    
    clearml_api_host: str = "http://clearml-server:8080"
    clearml_web_host: str = "http://clearml-server:8008"
    clearml_access_key: Optional[str] = None
    clearml_secret_key: Optional[str] = None
    
    models_dir: str = "./models_storage"
    datasets_dir: str = "./data"
    
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
