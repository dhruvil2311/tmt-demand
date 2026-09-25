# Deployment

## Local Docker deployment

```bash
cp .env.example .env
docker compose up --build
```

Wait for:

- PostgreSQL to become healthy;
- MLflow to become healthy;
- Airflow initialization to complete.

Run training once from the Airflow UI by unpausing and triggering `tmt_ml_training_pipeline`, or run the local training commands from the host while MLflow is running.

## Container roles

### `postgres`

Stores MLflow and Airflow metadata.

### `mlflow`

Provides tracking, artifact serving and model registry.

### `api`

Serves real-time and batch predictions.

### `airflow-webserver`

Provides the orchestration UI.

### `airflow-scheduler`

Runs training and monitoring schedules.

## Production deployment shape

For cloud deployment, the same modules can be split into independent services:

- managed PostgreSQL;
- MLflow server on Kubernetes or VM;
- object storage for MLflow artifacts;
- S3/GCS/Azure-backed DVC remote;
- Airflow on Kubernetes/managed Airflow;
- FastAPI behind an API gateway;
- container registry + CI/CD;
- managed monitoring/alerting.

## Secrets

Do not put production MLflow, cloud, database or API credentials into `.env` committed to Git. Use a secrets manager, workload identity or platform-native secret store.
