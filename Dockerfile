FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p grpc_generated && python scripts/generate_grpc.py || echo "gRPC generation will happen at runtime"

RUN mkdir -p /root/.clearml

EXPOSE 8000 50051 8501

CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
