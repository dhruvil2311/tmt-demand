# Getting Started

## Prerequisites

- Python 3.11
- Docker Desktop / Docker Engine
- Git
- DVC (`pip install dvc` is enough for the local demo)

## Local-only run

```bash
pip install -r requirements.txt
pip install -e .
python -m tmt_mlops.data.generate
python -m tmt_mlops.pipeline.ingest
python -m tmt_mlops.pipeline.validate
python -m tmt_mlops.pipeline.transform
```

The pipeline is intentionally split into separate commands so every stage has an observable input and output.

## MLflow-backed run

Start PostgreSQL and MLflow:

```bash
docker compose up -d postgres mlflow
```

Set the tracking URI:

```bash
export MLFLOW_TRACKING_URI=http://localhost:5000
```

Train/evaluate/register:

```bash
python -m tmt_mlops.model.train
python -m tmt_mlops.model.evaluate
python -m tmt_mlops.model.register
```

The registered model will appear as `tmt-demand-forecast` with a `staging` alias and, when it improves on the existing production model, a `production` alias.

## Complete stack

```bash
docker compose up --build
```

Then visit:

- MLflow: `http://localhost:5000`
- Airflow: `http://localhost:8080`
- FastAPI: `http://localhost:8000/docs`

## DVC workflow

For real data, keep raw data outside Git and version it with DVC:

```bash
dvc init
dvc remote add -d local ./dvc_store
dvc add data/raw/demand.csv
dvc push
```

For a cloud remote, replace `./dvc_store` with your S3/Azure/GCS-compatible remote and configure credentials outside Git.
