FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get install -y --no-install-recommends gcc libpq-dev curl && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir mlflow==2.18.0 psycopg2-binary==2.9.10 SQLAlchemy==2.0.36 alembic==1.14.1
EXPOSE 5000
CMD ["sh", "-c", "mlflow server --host 0.0.0.0 --port 5000 --serve-artifacts --backend-store-uri \"${BACKEND_STORE_URI:-postgresql+psycopg2://mlflow:mlflow@postgres:5432/mlflow}\" --artifacts-destination \"${ARTIFACT_ROOT:-/mlartifacts}\""]
