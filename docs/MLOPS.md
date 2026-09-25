# MLOps Workflow

## 1. Data versioning

DVC tracks `data/raw/demand.csv`. In a real deployment the dataset should live in object storage while Git holds the DVC pointer.

## 2. Experiment tracking

Every training run creates an MLflow run and records:

- model hyperparameters;
- row and feature counts;
- test metrics;
- baseline metrics;
- model artifact;
- evaluation JSON.

Run at least ten experiments:

```bash
python scripts/run_experiments.py --runs 10
```

## 3. Model registry

The registration stage creates a version under `tmt-demand-forecast`, assigns `staging`, and conditionally assigns `production` if test RMSE improves against the current production alias.

Aliases intentionally act as deployable pointers:

- `staging` = latest candidate;
- `production` = currently approved serving version.

## 4. Serving

FastAPI resolves:

```text
models:/tmt-demand-forecast@production
```

This makes the registry the source of truth for serving.

## 5. Orchestration

Airflow runs:

```text
ingest -> validate -> transform -> train -> evaluate -> register
```

The monitoring DAG runs batch inference and drift detection. When drift is detected above threshold, it triggers the training DAG.

## 6. Reproducible deployment

Docker freezes application dependencies and external service wiring. MLflow and Airflow metadata are stored in PostgreSQL. Artifacts are stored in a mounted MLflow artifact volume in the demo stack.
