# Production Operations

## Deployment lifecycle

```text
Git push
  ↓
CI → lint → tests → image build
  ↓
Container deployment
  ↓
health/live
  ↓
health/ready
  ↓
MLflow production alias
  ↓
Inference traffic
  ↓
Audit + Prometheus metrics
  ↓
Scheduled monitoring
  ↓
Drift detected
  ↓
Airflow / cloud cron retraining
  ↓
Candidate evaluation
  ↓
Champion promotion or rejection
```

## Reliability controls

- Liveness and readiness endpoints are separate.
- Model loading is cached to keep inference latency low.
- The serving URI targets an MLflow alias rather than a hard-coded model version.
- Model promotion is gated by evaluation metrics.
- A rollback script can move the production alias to a known-good version without changing application code.
- Prediction requests are audited with request ID, model version, prediction and latency.
- Prometheus counters/histograms expose request volume, prediction volume and latency.
- API payloads use Pydantic bounds to reject obviously invalid values before inference.
- GZip, CORS, security headers and API-key controls are enabled at the service boundary.

## Rollback

```bash
export MLFLOW_TRACKING_URI=http://localhost:5000
export MLFLOW_MODEL_NAME=tmt-demand-forecast
python scripts/rollback_model.py --version 3
```

The application continues to read `@production`, so no application redeploy is required.

## Model promotion

```bash
python scripts/promote_model.py --version 4 --alias production
```

Use `staging`, `candidate`, and `production` aliases to make the lifecycle visible in MLflow.

## Incident examples

### Readiness is 503

Check:

```bash
curl http://localhost:8000/health/ready
```

Then inspect MLflow reachability and confirm that the configured alias exists.

### Drift alert fires repeatedly

Inspect:

```text
reports/drift_report.html
data/monitoring/drift_result.json
```

Confirm the monitoring dataset is actually new data and not a duplicated batch.

### Candidate is not promoted

Open `reports/evaluation.json`. The registry only promotes a candidate when its RMSE improves relative to the current production alias.

## Disaster recovery concept

Keep these sources of truth separate:

- Code: Git
- Dataset snapshots: DVC/object storage
- Experiments + registry metadata: MLflow/Postgres
- Application audit: managed Postgres
- Container build: Dockerfile

This makes it possible to recreate the system rather than relying on one machine's filesystem.
