import grpc
import json
import pandas as pd
import sys
from grpc_generated import ml_service_pb2, ml_service_pb2_grpc


def create_client(host='localhost', port=50051):
    channel = grpc.insecure_channel(f'{host}:{port}')
    return ml_service_pb2_grpc.MLServiceStub(channel)


def health_check(client):
    response = client.HealthCheck(ml_service_pb2.HealthRequest())
    print(f"Health: {response.status} - {response.message}")


def get_available_models(client):
    response = client.GetAvailableModels(ml_service_pb2.Empty())
    print(f"Available models: {response.model_types}")


def train_model(client, model_type, model_name, dataset_path, hyperparameters=None):
    with open(dataset_path, 'rb') as f:
        dataset_data = f.read()
    
    request = ml_service_pb2.TrainRequest(
        model_type=model_type,
        model_name=model_name,
        hyperparameters_json=json.dumps(hyperparameters or {}),
        dataset=dataset_data
    )
    
    response = client.TrainModel(request)
    print(f"Training result: {response.message}")


def predict(client, model_name, data):
    feature_vectors = [
        ml_service_pb2.FeatureVector(features=row)
        for row in data
    ]
    
    request = ml_service_pb2.PredictRequest(
        model_name=model_name,
        data=feature_vectors
    )
    
    response = client.Predict(request)
    print(f"Predictions: {response.predictions}")
    return response.predictions


def list_models(client):
    response = client.ListModels(ml_service_pb2.Empty())
    print(f"Trained models:")
    for model in response.models:
        print(f"  - {model.name} ({model.model_type}), trained: {model.is_trained}")


def get_model_info(client, model_name):
    request = ml_service_pb2.ModelInfoRequest(model_name=model_name)
    response = client.GetModelInfo(request)
    print(f"Model info: {response.name}, type: {response.model_type}, trained: {response.is_trained}")
    print(f"Hyperparameters: {response.hyperparameters_json}")


def delete_model(client, model_name):
    request = ml_service_pb2.DeleteModelRequest(model_name=model_name)
    response = client.DeleteModel(request)
    print(f"Delete result: {response.message}")


def list_datasets(client):
    response = client.ListDatasets(ml_service_pb2.Empty())
    print(f"Available datasets:")
    for dataset in response.datasets:
        print(f"  - {dataset.name}")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python grpc_client.py <command> [args...]")
        print("Commands: health, models, train, predict, list, info, delete, datasets")
        sys.exit(1)
    
    client = create_client()
    command = sys.argv[1]
    
    if command == 'health':
        health_check(client)
    elif command == 'models':
        get_available_models(client)
    elif command == 'train':
        if len(sys.argv) < 5:
            print("Usage: train <model_type> <model_name> <dataset_path> [hyperparameters_json]")
            sys.exit(1)
        hyperparams = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
        train_model(client, sys.argv[2], sys.argv[3], sys.argv[4], hyperparams)
    elif command == 'predict':
        if len(sys.argv) < 4:
            print("Usage: predict <model_name> <data_csv_path>")
            sys.exit(1)
        df = pd.read_csv(sys.argv[3])
        data = df.values.tolist()
        predict(client, sys.argv[2], data)
    elif command == 'list':
        list_models(client)
    elif command == 'info':
        if len(sys.argv) < 3:
            print("Usage: info <model_name>")
            sys.exit(1)
        get_model_info(client, sys.argv[2])
    elif command == 'delete':
        if len(sys.argv) < 3:
            print("Usage: delete <model_name>")
            sys.exit(1)
        delete_model(client, sys.argv[2])
    elif command == 'datasets':
        list_datasets(client)
    else:
        print(f"Unknown command: {command}")
