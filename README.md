# MLOps hw 1

Система для обучения и управления ML-моделями с поддержкой REST API, gRPC и интерактивного дашборда.

## Описание

Проект реализует полнофункциональную систему для работы с ML-моделями:

- **REST API** (FastAPI) для управления моделями и датасетами
- **gRPC сервис** с аналогичным функционалом
- **Streamlit дашборд** для интерактивной работы
- Интеграция с **DVC** для версионирования датасетов
- Интеграция с **ClearML** для экспериментов и моделей
- Хранение моделей в **MinIO (S3)**
- Деплой в **Minikube**

## Установка и запуск

### 1. Подготовка окружения

```bash
minikube start --driver=docker
minikube -p minikube docker-env --shell powershell | Invoke-Expression
```

### 2. Установка зависимостей

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Генерация gRPC кода

```bash
make generate-grpc
```

### 4. Запуск в Minikube

```bash
make deploy
```

Эта команда:
- Соберет Docker образ
- Создаст namespace `mlops-hw1`
- Задеплоит MinIO, REST API, gRPC сервис и дашборд
- Выведет URL для доступа к дашборду

### 5. Доступ к сервисам

После деплоя вы получите:
- **Dashboard**: `http://<minikube-ip>:<node-port>` (порт будет выведен в консоль)
- **REST API**: `http://<minikube-ip>:<node-port>` (через port-forward или NodePort)
- **MinIO Console**: `http://<minikube-ip>:<node-port>`

Для доступа к API извне кластера:

```bash
kubectl port-forward -n mlops-hw1 svc/ml-service 8000:8000
kubectl port-forward -n mlops-hw1 svc/grpc-service 50051:50051
kubectl port-forward -n mlops-hw1 svc/dashboard 8501:8501
```

## Использование

### REST API

#### Доступные эндпоинты:

- `GET /health` - Проверка статуса сервиса
- `GET /models/available` - Список доступных типов моделей
- `POST /models/train` - Обучение модели
- `POST /models/predict` - Получение предсказаний
- `GET /models` - Список обученных моделей
- `GET /models/{model_name}` - Информация о модели
- `POST /models/{model_name}/retrain` - Переобучение модели
- `DELETE /models/{model_name}` - Удаление модели
- `GET /datasets` - Список датасетов
- `POST /datasets/upload` - Загрузка датасета (TODO ломается на dvc)

#### Примеры запросов:

Свагер на /docs

### gRPC

#### Запуск gRPC сервера

gRPC сервис запускается автоматически в Kubernetes. Для локального запуска:

```bash
python run_grpc.py
```

#### Использование gRPC клиента

```bash
# Проверка здоровья
python scripts/grpc_client.py health

# Список доступных моделей
python scripts/grpc_client.py models

# Обучение модели
python scripts/grpc_client.py train linear my_model dataset.csv '{"C": 1.0}'

# Предсказание
python scripts/grpc_client.py predict my_model test_data.csv

# Список обученных моделей
python scripts/grpc_client.py list

# Информация о модели
python scripts/grpc_client.py info my_model

# Удаление модели
python scripts/grpc_client.py delete my_model

# Список датасетов
python scripts/grpc_client.py datasets
```

### Streamlit Dashboard

Дашборд доступен после деплоя через port-forward или NodePort.

**Вкладки:**
1. **Датасеты** - просмотр, загрузка и управление датасетами
2. **Инференс** - получение предсказаний от обученных моделей
3. **Обучение** - обучение и переобучение моделей с настройкой гиперпараметров

## Доступные модели

### LinearModel (LogisticRegression)
Гиперпараметры:
- `C` (float): Регуляризация (по умолчанию: 1.0)
- `max_iter` (int): Максимум итераций (по умолчанию: 1000)
- `solver` (str): Алгоритм (по умолчанию: 'lbfgs')
- `random_state` (int): Seed для воспроизводимости

### TreeModel (RandomForestClassifier)
Гиперпараметры:
- `n_estimators` (int): Количество деревьев (по умолчанию: 100)
- `max_depth` (int): Максимальная глубина (по умолчанию: 10)
- `min_samples_split` (int): Минимум образцов для разделения (по умолчанию: 2)
- `min_samples_leaf` (int): Минимум образцов в листе (по умолчанию: 1)
- `random_state` (int): Seed для воспроизводимости

## Формат датасетов

Датасеты должны быть в формате CSV:
- Последний столбец - целевая переменная (`target`)
- Или все столбцы кроме последнего - признаки, последний - целевая переменная

Пример:
```csv
feature1,feature2,feature3,target
2.5,3.1,1.2,0
5.2,1.8,2.3,0
1.2,8.3,9.1,1
3.4,9.2,10.5,1
```

**Важно:** 
- Количество признаков в данных для предсказания должно точно соответствовать количеству признаков, на которых была обучена модель
- Для линейных моделей рекомендуется использовать данные с более выраженной разделимостью классов для лучших результатов
- Датасет должен содержать достаточное количество примеров для каждого класса

## DVC интеграция

Датасеты версионируются через DVC и хранятся в MinIO.

Конфигурация DVC находится в `.dvc/config` и указывает на MinIO как remote storage.

## ClearML интеграция

Каждое обучение модели создает отдельный эксперимент в ClearML:
- Параметры обучения сохраняются
- Модели загружаются в ClearML
- Веса хранятся в S3 (MinIO)

Для работы с ClearML необходимо настроить credentials (см. документацию ClearML).

## Удаление

Для удаления всех сервисов из Minikube:

```bash
make undeploy
```

## Локальный запуск (без Kubernetes)

Для локального запуска (требует docker-compose для MinIO):

```bash
make local-run
```

Или вручную:

```bash
docker-compose up -d

python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
python run_grpc.py
python run_dashboard.py
```

## Дополнительная информация

- Swagger документация доступна по адресу `/docs` после запуска REST API
- Все модели сохраняются локально и в S3 (MinIO)
- Датасеты версионируются через DVC
- Эксперименты и модели отслеживаются в ClearML
