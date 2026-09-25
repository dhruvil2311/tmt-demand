# Development Workflow

## Local Python

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pip install -e .
```

## Fast feedback

```bash
make test
make lint
```

## Full pipeline

```bash
make pipeline
```

## Experiment sweep

```bash
make experiments
```

This creates an MLflow run for each configuration and writes a sorted comparison table to `reports/experiment_comparison.csv`.

## Data versioning

```bash
dvc status
dvc repro
```

## Drift demonstration

```bash
make shifted
make drift
```

## Database migration

```bash
alembic upgrade head
```

## API

```bash
make api
```

Then visit `/docs`.
