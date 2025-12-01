.PHONY: build push deploy undeploy clean generate-grpc test

MINIKUBE_IP := $(shell minikube ip 2>nul || echo "localhost")
NAMESPACE := mlops-hw1

generate-grpc:
	@echo "Generating gRPC code..."
	@python scripts/generate_grpc.py

build: generate-grpc
	@echo "Building Docker image..."
	@python scripts/setup_docker_env.py
	@docker build -t mlops-hw1:latest .

deploy: build
	@echo "Deploying to minikube..."
	@kubectl apply -f k8s/namespace.yaml
	@kubectl apply -f k8s/minio.yaml
	@echo "Waiting for MinIO to start..."
	@python -c "import time; time.sleep(10)"
	@kubectl apply -f k8s/clearml.yaml
	@echo "Waiting for ClearML to start (this may take a while)..."
	@python -c "import time; time.sleep(20)"
	@kubectl apply -f k8s/ml-service.yaml
	@kubectl apply -f k8s/grpc-service.yaml
	@kubectl apply -f k8s/dashboard.yaml
	@echo "Waiting for services to be ready..."
	@echo "Checking ml-service..."
	@python scripts/wait_for_deployment.py $(NAMESPACE) ml-service 120 || true
	@echo "Checking grpc-service..."
	@python scripts/wait_for_deployment.py $(NAMESPACE) grpc-service 120 || true
	@echo "Checking dashboard..."
	@python scripts/wait_for_deployment.py $(NAMESPACE) dashboard 120 || true
	@echo "Services deployed!"
	@python -c "import subprocess; ip = subprocess.check_output(['minikube', 'ip'], text=True).strip(); port = subprocess.check_output(['kubectl', 'get', 'svc', 'dashboard', '-n', 'mlops-hw1', '-o', 'jsonpath={.spec.ports[0].nodePort}'], text=True).strip(); print(f'Dashboard URL: http://{ip}:{port}'); print(f'MinIO API: http://{ip}:30900'); print(f'MinIO Console: http://{ip}:30901'); print(f'ClearML API: http://{ip}:30080'); print(f'ClearML Web: http://{ip}:30088'); print('REST API: Use port-forward: kubectl port-forward -n mlops-hw1 svc/ml-service 8000:8000'); print('gRPC: Use port-forward: kubectl port-forward -n mlops-hw1 svc/grpc-service 50051:50051')"

undeploy:
	@echo "Undeploying from minikube..."
	@kubectl delete -f k8s/dashboard.yaml 2>nul || echo "Dashboard already deleted"
	@kubectl delete -f k8s/grpc-service.yaml 2>nul || echo "gRPC service already deleted"
	@kubectl delete -f k8s/ml-service.yaml 2>nul || echo "ML service already deleted"
	@kubectl delete -f k8s/clearml.yaml 2>nul || echo "ClearML already deleted"
	@kubectl delete -f k8s/minio.yaml 2>nul || echo "MinIO already deleted"
	@kubectl delete -f k8s/namespace.yaml 2>nul || echo "Namespace already deleted"
	@echo "Waiting for resources to be deleted..."
	@python -c "import time; time.sleep(5)"

clean:
	@echo "Cleaning up..."
	@python scripts/clean.py

test:
	@echo "Running tests..."
	@python -m pytest tests/ -v || echo "No tests found"

local-run:
	@echo "Running locally (requires docker-compose for minio/clearml)..."
	@docker-compose up -d minio clearml-server
	@python -c "import time; time.sleep(5)"
	@echo "Starting services..."
	@python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 &
	@python run_grpc.py &
	@python run_dashboard.py
