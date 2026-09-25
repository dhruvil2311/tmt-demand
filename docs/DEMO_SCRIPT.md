# 3-minute resume demo script

Open the live service root page.

## 1. Show the architecture

Say:

> "This is not just a trained model. The model is versioned in DVC, experiments are tracked in MLflow, promotion happens through registry aliases, the model is served behind FastAPI, predictions are audited in Postgres, and drift can trigger retraining through Airflow."

## 2. Run a prediction

Use the default form and click **Run production-style prediction**.

Point out:

- prediction value
- model version
- alias
- request ID
- latency

## 3. Open `/docs`

Show:

- typed request schema
- real-time prediction
- batch prediction
- shadow prediction
- health endpoints

## 4. Open MLflow

Show:

- experiment runs
- candidate metrics
- registered model
- `staging`
- `production`

Explain that production traffic targets an alias instead of a hard-coded version.

## 5. Explain drift

Open `docs/MONITORING.md` and show the generated Evidently report. Then show the Airflow `tmt_monitor_and_retrain` DAG.

## 6. Explain rollback

Show:

```bash
python scripts/rollback_model.py --version <known-good-version>
```

The application does not need to be rebuilt because the production alias moves in the registry.
