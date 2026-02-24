from clearml import Task, OutputModel, Dataset
from typing import Optional, Dict, Any
import logging
import os
from pathlib import Path
from config import settings

logger = logging.getLogger(__name__)


class ClearMLIntegration:
    def __init__(self):
        self.current_task: Optional[Task] = None
        self.current_model: Optional[OutputModel] = None
        self._setup_clearml_config()

    def _setup_clearml_config(self):
        clearml_config_dir = Path.home() / ".clearml"
        clearml_config_dir.mkdir(parents=True, exist_ok=True)
        
        config_file = clearml_config_dir / "clearml.conf"
        
        api_host = settings.clearml_api_host
        web_host = settings.clearml_web_host
        
        config_content = f"""api {{
    api_server {api_host}
    web_server {web_host}
    
    credentials {{
        "access_key" = ""
        "secret_key" = ""
    }}
    
    storage {{
        cache {{
            default_base_dir = "/tmp/clearml_cache"
        }}
    }}
    
    sdk {{
        log {{
            task {{
                output_uri = ""
            }}
        }}
    }}
}}
"""
        
        try:
            with open(config_file, 'w') as f:
                f.write(config_content)
            logger.info(f"ClearML config created at {config_file}")
        except Exception as e:
            logger.warning(f"Could not create ClearML config file: {e}")
        
        os.environ.setdefault('CLEARML_API_HOST', api_host)
        os.environ.setdefault('CLEARML_WEB_HOST', web_host)

    def start_experiment(self, model_name: str, hyperparameters: Dict[str, Any]):
        try:
            task = Task.init(
                project_name="MLOps-HW1",
                task_name=f"{model_name}_training",
                output_uri=settings.minio_endpoint,
                auto_connect_streams=False,
                reuse_last_task_id=False,
                continue_last_task=False
            )
            task.set_parameters(hyperparameters)
            self.current_task = task
            
            model = OutputModel(task=task, name=model_name)
            self.current_model = model
            
            logger.info(f"Запущен ClearML эксперимент для {model_name}")
            return task, model
        except Exception as e:
            logger.warning(f"Не удалось инициализировать ClearML эксперимент: {e}")
            logger.warning("Обучение продолжится без ClearML")
            return None, None

    def upload_model(self, model_path: str, model_name: str):
        if self.current_model:
            try:
                self.current_model.update_weights(model_path)
                logger.info(f"Загружен модель {model_name} в ClearML")
            except Exception as e:
                logger.warning(f"Не удалось загрузить модель в ClearML: {e}")

    def finish_experiment(self):
        if self.current_task:
            try:
                self.current_task.close()
                logger.info("Закрыт ClearML эксперимент")
            except Exception as e:
                logger.warning(f"Не удалось закрыть ClearML эксперимент: {e}")

    def get_model_from_clearml(self, model_id: str) -> Optional[str]:
        try:
            model = OutputModel(model_id=model_id)
            local_path = model.get_local_copy()
            logger.info(f"Загружен модель {model_id} из ClearML")
            return local_path
        except Exception as e:
            logger.error(f"Ошибка загрузки модели из ClearML: {e}")
            return None
