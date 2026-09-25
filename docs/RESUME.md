# Resume-ready project entry

## TMT Demand Intelligence — Production MLOps Platform

**Stack:** Python, scikit-learn, MLflow, Airflow, DVC, FastAPI, Docker, PostgreSQL, Evidently, Prometheus

- Built an end-to-end production-style ML platform for TMT/steel demand forecasting, covering data ingestion, schema validation, feature engineering, reproducible training and model evaluation.
- Implemented MLflow experiment tracking and Registry aliases (`staging` / `production`) with metric-gated promotion and rollback without application redeployment.
- Developed a versioned FastAPI inference service with Pydantic input contracts, batch inference, readiness probes, API-key protection, rate limiting, request IDs and audit persistence in PostgreSQL.
- Added Evidently/KS-based feature drift monitoring with Airflow-triggered retraining and a separate monitoring/retraining workflow.
- Containerized the complete platform with Docker Compose and added a Render Blueprint for a cloud demo environment with public API, private MLflow, managed PostgreSQL and scheduled retraining.
- Added CI, unit tests, database migrations, Prometheus metrics, operational runbooks, model card and data-contract documentation.

### Portfolio impact statement

This project demonstrates the full lifecycle after model training: reproducibility, data contracts, experiment governance, deployment, model promotion, observability, drift detection, retraining and rollback.
