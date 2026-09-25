# Troubleshooting

## `Model not found` in FastAPI

The API expects the production registry alias to exist. Run training/evaluation/registration first:

```bash
python -m tmt_mlops.model.train
python -m tmt_mlops.model.evaluate
python -m tmt_mlops.model.register
```

Ensure `MLFLOW_TRACKING_URI` points to the same MLflow server used by registration.

## Airflow DAG cannot import `tmt_mlops`

The Airflow image sets `PYTHONPATH=/opt/project/src` and installs the package with `pip install -e .`. Rebuild after source changes:

```bash
docker compose build airflow-init airflow-webserver airflow-scheduler
```

## PostgreSQL database does not exist

The first PostgreSQL startup executes `docker/postgres-init.sql`. If you changed database initialization after the volume was already created, recreate volumes:

```bash
docker compose down -v
docker compose up --build
```

Do this only when deleting local demo data is acceptable.

## Evidently API differences

Evidently has changed public APIs across major releases. This project pins a compatible 0.4.x version. If you intentionally upgrade Evidently, re-run the drift tests and update `src/tmt_mlops/monitoring/drift.py` rather than blindly changing imports.

## DVC push fails

The demo uses a local remote. For remote storage, configure the appropriate backend and credentials. Never hard-code cloud credentials in `dvc` config committed to Git.
