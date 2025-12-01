import os
import subprocess
from typing import List, Optional
import logging
from config import settings

logger = logging.getLogger(__name__)


class DVCIntegration:
    def __init__(self):
        self.datasets_dir = settings.datasets_dir
        os.makedirs(self.datasets_dir, exist_ok=True)

    def list_datasets(self) -> List[str]:
        try:
            result = subprocess.run(
                ['dvc', 'list', '.', '--dvc-only'],
                capture_output=True,
                text=True,
                cwd=os.getcwd()
            )
            if result.returncode == 0:
                datasets = [line.strip() for line in result.stdout.split('\n') if line.strip()]
                logger.info(f"Найдено {len(datasets)} датасетов в DVC")
                return datasets
            return []
        except Exception as e:
            logger.error(f"Ошибка получения списка датасетов из DVC: {e}")
            return []

    def get_dataset(self, dataset_name: str) -> Optional[str]:
        try:
            dataset_path = os.path.join(self.datasets_dir, dataset_name)
            if os.path.exists(dataset_path):
                return dataset_path
            
            result = subprocess.run(
                ['dvc', 'pull', dataset_name],
                capture_output=True,
                text=True,
                cwd=os.getcwd()
            )
            if result.returncode == 0:
                logger.info(f"Загружен датасет {dataset_name} из DVC")
                return dataset_path
            return None
        except Exception as e:
            logger.error(f"Ошибка получения датасета {dataset_name}: {e}")
            return None

    def add_dataset(self, dataset_path: str, dataset_name: str):
        try:
            target_path = os.path.join(self.datasets_dir, dataset_name)
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            
            import shutil
            shutil.copy2(dataset_path, target_path)
            
            subprocess.run(
                ['dvc', 'add', target_path],
                cwd=os.getcwd(),
                check=True
            )
            
            subprocess.run(
                ['dvc', 'push'],
                cwd=os.getcwd(),
                check=True
            )
            
            logger.info(f"Добавлен датасет {dataset_name} в DVC")
        except Exception as e:
            logger.error(f"Ошибка добавления датасета {dataset_name}: {e}")
            raise
