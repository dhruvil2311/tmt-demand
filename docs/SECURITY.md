# Security & Threat Model

## Assets

- Model artifacts
- MLflow registry metadata
- PostgreSQL audit data
- API credentials
- ERP-derived demand data

## Controls implemented

| Risk | Control |
|---|---|
| Invalid inference payload | Pydantic field bounds |
| Unauthenticated admin action | API key dependency |
| Public demo abuse | Rate limiting |
| Sensitive secrets in source | `.env` + Render secret references |
| Broken model deployment | readiness endpoint + registry alias |
| Model regression | metric-gated promotion |
| Silent model change | MLflow version + alias metadata |
| Missing traceability | request IDs + audit table |
| Dependency risk | CI `pip-audit` + Bandit |
| Unsafe browser/API frame embedding | response security headers |

## Production hardening still expected

For a real enterprise environment, add an identity provider, private networking, managed secret manager, WAF/API gateway, distributed Redis rate limiting, network policy and encrypted object-storage DVC remote.

The repository deliberately distinguishes portfolio-grade implementation from claims of enterprise certification.
