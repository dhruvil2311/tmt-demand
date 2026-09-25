# Architecture Decisions

## Why an alias instead of a hard-coded model version?

The API loads `models:/tmt-demand-forecast@production`. A model version can therefore change independently from application source code. Promotion becomes a registry operation rather than a code modification.

## Why keep the demo fallback?

Cloud hobby deployments can experience a cold-start or a registry initialization race. The bundled demo model makes the public resume demo deterministic. Production settings can disable the fallback completely.

## Why Airflow and a cloud Cron Job?

Airflow demonstrates enterprise workflow orchestration locally. The Render profile uses a simple scheduled container because the portfolio demo does not need a full public Airflow cluster. The Python modules are identical in both paths, so orchestration is separated from business logic.

## Why PostgreSQL?

Prediction audit records and MLflow metadata are relational workloads. PostgreSQL gives durable persistence and lets the project demonstrate model metadata plus application observability rather than storing state only in local files.

## Why a small custom dashboard?

The root page gives a hiring manager a zero-setup visual demo while `/docs` exposes the underlying API. It is intentionally small so the ML and MLOps architecture remains the centerpiece.
