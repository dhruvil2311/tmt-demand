# Operations Runbook

## API returns 503 on /predict

1. Open `/health`.
2. Check `model_loaded`.
3. Verify MLflow is reachable from the API container.
4. Check that `tmt-demand-forecast@production` exists.
5. Check MLflow server logs.

## Training pipeline fails validation

1. Inspect the failing column in the Airflow task logs.
2. Compare the incoming data to `docs/DATA_CONTRACT.md`.
3. Do not bypass validation to force a model run.
4. Correct or quarantine the source data and rerun the pipeline.

## Drift alert fires

1. Open `reports/drift_report.html`.
2. Inspect which features moved.
3. Compare drift timing to known business events.
4. Check realized model error once ground-truth labels are available.
5. Allow retraining only when the new data is valid and representative.

## Roll back production model

MLflow aliases make rollback straightforward. Identify a previously registered version and move the `production` alias to that version using the MLflow UI or `MlflowClient.set_registered_model_alias`.

## Disaster recovery

Back up:

- PostgreSQL metadata;
- MLflow artifact store;
- DVC remote;
- Git repository;
- deployment manifests.

The model registry alone is not a full backup strategy.
