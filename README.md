# TMT Demand Intelligence — Production MLOps Platform

> **Resume-grade end-to-end machine learning system:** reproducible data, validation gates, MLflow experiments + Registry, metric-gated model promotion, FastAPI real-time/batch inference, PostgreSQL auditability, Prometheus observability, Evidently drift monitoring, Airflow retraining and cloud deployment-as-code.

**Live demo:** `https://<your-render-service>.onrender.com/`  
**API docs:** `https://<your-render-service>.onrender.com/docs`  
**Cloud IaC:** `render.yaml`

---

## Why this project is different from a normal ML portfolio project

A normal ML project often ends at:

```text
CSV → notebook → model.pkl → accuracy
```

This project continues after the model is trained:

```text
                  ┌──────────────────────────────────────────────────────┐
                  │                 DATA / VERSIONING                     │
ERP / CSV ───────► DVC → ingest → schema + quality gate → features      │
                  └─────────────────────────┬────────────────────────────┘
                                            │
                                            ▼
                  ┌──────────────────────────────────────────────────────┐
                  │                  MODEL LIFECYCLE                     │
                  │ baseline → 10+ experiments → MLflow → evaluation    │
                  │                           ↓                           │
                  │                  candidate / staging / production   │
                  └─────────────────────────┬────────────────────────────┘
                                            │
                                            ▼
                  ┌──────────────────────────────────────────────────────┐
                  │                    SERVING                           │
                  │ FastAPI → validation → model alias → prediction     │
                  │      ├── realtime                                  │
                  │      └── batch CSV                                  │
                  └─────────────────────────┬────────────────────────────┘
                                            │
                                            ▼
                  ┌──────────────────────────────────────────────────────┐
                  │             OBSERVABILITY + GOVERNANCE               │
                  │ Postgres audit → request IDs → Prometheus metrics   │
                  │ Evidently/KS drift → Airflow decision → retraining  │
                  └─────────────────────────┬────────────────────────────┘
                                            │
                               drift / scheduled retrain
                                            │
                                            └──────────────► training
```

---

## Business problem

**TMT/steel distributor demand forecasting** for daily tons by SKU and region.

The included dataset is synthetic but shaped like operational ERP data. It contains:

- SKU and region
- selling price and competitor price
- inventory
- promotions and holidays
- rainfall and temperature
- order count
- historical demand lags

The model forecasts demand in tons so a distributor can reason about procurement and inventory decisions.

---

## Engineering scope

### Data engineering

- deterministic synthetic ERP data generator
- DVC data versioning
- time-aware train/test split
- feature engineering package
- explicit data contract
- validation gate for schema, nulls, duplicates, types, ranges and basic distribution rules

### ML engineering

- baseline model for honest comparison
- scikit-learn production pipeline
- 10+ reproducible experiments
- MLflow params, metrics, model artifacts and tags
- model signature and registry
- metric-gated promotion
- staging/production aliases
- rollback tooling
- shadow prediction endpoint for staging vs production comparison

### Serving

- FastAPI
- versioned API namespace
- Pydantic input constraints
- realtime inference
- CSV batch inference
- health/liveness/readiness probes
- request IDs
- response security headers
- GZip
- CORS configuration
- API-key protection for administrative operations
- bounded in-process rate limiter for demo safety

### Persistence / observability

- PostgreSQL audit log for predictions
- model version + alias captured with every prediction
- latency captured per inference
- system event table
- Prometheus metrics endpoint
- model-loading counters
- inference volume and latency metrics

### Monitoring / automation

- Evidently drift report
- KS-based numeric drift
- categorical distribution checks
- configurable drift threshold
- Airflow monitoring → decision → retraining DAG
- separate full training DAG

### Deployment

- multi-service Docker Compose
- MLflow + PostgreSQL + Airflow + API
- Alembic schema migration
- GitHub Actions CI
- dependency/security scanning
- Docker image build + API smoke test
- Render Blueprint
- public FastAPI demo service
- private MLflow service
- managed Postgres
- scheduled cloud trainer

---

## Repository structure

```text
.
├── .github/workflows/          CI, container build, Render deployment
├── alembic/                    DB migration definitions
├── configs/                    application config
├── dags/                       Airflow training + monitoring DAGs
├── data/                       raw/intermediate/processed demo data
├── docker/                     Airflow, MLflow and PostgreSQL setup
├── docs/                       architecture, security, operations, model card, API...
├── examples/                   API payloads + batch example
├── infra/                      deployment-related assets
├── models/                     demo/candidate model artifacts
├── scripts/                    bootstrap, experiments, promotion, rollback, health
├── src/tmt_mlops/              production Python package
│   ├── api/                    FastAPI application + schemas + security
│   ├── data/                   synthetic data generation
│   ├── db/                     SQLAlchemy persistence
│   ├── features/               feature package
│   ├── inference/              batch inference
│   ├── model/                  training/evaluation/registration
│   ├── monitoring/             drift detection
│   ├── observability/          Prometheus metrics
│   ├── pipeline/               ingest/validate/transform
│   ├── registry/               registry lifecycle helpers
│   ├── services/               audit + model service
│   └── utils/                  config/logging/metrics/MLflow utilities
├── tests/                      unit + API tests
├── web/                        zero-setup live demo dashboard
├── Dockerfile                  API container
├── docker-compose.yml          local full platform
├── dvc.yaml                    DVC pipeline
├── params.yaml                 reproducible parameters
├── render.yaml                 cloud infrastructure-as-code
├── ENV_SETUP.md                exact .env + deployment instructions
└── RESUME_SNIPPET.md           copy/paste resume entry
```

---

## Quick start: Docker

### 1. Configure

```bash
cp .env.example .env
```

See [`ENV_SETUP.md`](ENV_SETUP.md) for every required environment variable and production rules.

### 2. Start the platform

```bash
docker compose up -d --build
```

### 3. Bootstrap the MLflow registry

```bash
docker compose run --rm api python scripts/bootstrap_demo.py
```

### 4. Reload serving cache

```bash
curl -X POST http://localhost:8000/api/v1/model/reload
```

### 5. Open the services

| Service | URL |
|---|---|
| Live dashboard | http://localhost:8000/ |
| Swagger | http://localhost:8000/docs |
| MLflow | http://localhost:5000 |
| Airflow | http://localhost:8080 |

---

## Local Python mode

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pip install -e .
make pipeline
```

Run tests and lint:

```bash
make test
make lint
```

Run the 10-experiment sweep:

```bash
make experiments
```

Run the drift demonstration:

```bash
make shifted
make drift
```

---

## Model lifecycle

The API targets:

```text
models:/tmt-demand-forecast@production
```

A candidate is first registered under `staging`. The registration process compares candidate RMSE with the currently deployed production model. Only an improved candidate receives the `production` alias.

That means:

```text
new model version
      ↓
   staging
      ↓
 evaluation gate
   /        \
pass        fail
 ↓            ↓
production   stays staging
```

A rollback simply moves the alias back to a known-good version.

---

## Monitoring lifecycle

```text
reference features
      +
current features
      ↓
Evidently report
      +
KS / distribution checks
      ↓
drift share
      ↓
threshold gate
  ┌────┴─────┐
  │          │
stable     drift
  │          │
 stop      retrain
```

The intentionally shifted dataset demonstrates this behavior without requiring real company data.

---

## Public demo deployment

### Render

The repository includes `render.yaml` for a cloud deployment profile containing:

- public FastAPI web service
- private MLflow service
- persistent MLflow artifact disk
- managed PostgreSQL
- scheduled training container

Deploy using the Render Blueprint workflow, then put the generated URL into `RESUME_SNIPPET.md`.

Full instructions: [`docs/CLOUD_DEPLOY.md`](docs/CLOUD_DEPLOY.md)

Environment configuration: [`ENV_SETUP.md`](ENV_SETUP.md)

---

## Security posture

This is a portfolio project, not a claim of enterprise certification. It intentionally includes production patterns while documenting the remaining enterprise controls.

Implemented:

- secret separation through environment variables
- API key protection for admin actions
- bounded input schemas
- rate limiting
- request IDs
- audit trail
- security response headers
- dependency scanning
- Bandit scan
- separate liveness/readiness checks
- rollback path

See [`docs/SECURITY.md`](docs/SECURITY.md).

---

## What to demonstrate in an interview

1. Submit a live prediction.
2. Show its request ID, latency and model version.
3. Open MLflow and show the run that produced that version.
4. Show the `production` alias.
5. Open Airflow and show the training/monitoring DAGs.
6. Explain the drift gate.
7. Show `rollback_model.py` and explain why no source-code deployment is necessary for a registry alias rollback.
8. Open `/docs` and demonstrate batch inference plus shadow prediction.

See [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md).

---

## Resume entry

Copy the version in [`RESUME_SNIPPET.md`](RESUME_SNIPPET.md).

The project is intentionally written around the engineering responsibilities companies care about after the first model training run: reproducibility, deployment, governance, monitoring, retraining and recovery.

---

## Documentation

- [`ENV_SETUP.md`](ENV_SETUP.md) — environment variables and startup
- [`docs/CLOUD_DEPLOY.md`](docs/CLOUD_DEPLOY.md) — public deployment
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — system architecture
- [`docs/ARCHITECTURE_DECISIONS.md`](docs/ARCHITECTURE_DECISIONS.md) — design choices
- [`docs/DATA_CONTRACT.md`](docs/DATA_CONTRACT.md) — data contract
- [`docs/MLOPS.md`](docs/MLOPS.md) — MLOps lifecycle
- [`docs/MONITORING.md`](docs/MONITORING.md) — drift monitoring
- [`docs/API.md`](docs/API.md) — API reference
- [`docs/OPERATIONS.md`](docs/OPERATIONS.md) — operations and rollback
- [`docs/SECURITY.md`](docs/SECURITY.md) — security/threat model
- [`docs/MODEL_CARD.md`](docs/MODEL_CARD.md) — model limitations and intended use
- [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md) — 3-minute walkthrough
- [`docs/RESUME.md`](docs/RESUME.md) — resume-ready entry

---

## License

MIT.
