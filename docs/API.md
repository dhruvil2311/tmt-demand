# API Reference

Base URL: `http://localhost:8000`

## GET /health

Returns liveness and whether the production model has been loaded.

Example:

```json
{
  "status": "ok",
  "model_loaded": false,
  "timestamp": "2026-09-25T07:30:00Z"
}
```

## GET /model

Returns the MLflow registered model and production alias used by the service.

## POST /predict

Example request:

```json
{
  "date": "2026-01-15",
  "sku": "TMT_12MM",
  "region": "Mumbai",
  "price_per_ton": 56000,
  "competitor_price_per_ton": 55800,
  "inventory_tons": 420,
  "promotion": 0,
  "holiday": 0,
  "rainfall_mm": 1.2,
  "temperature_c": 27.4,
  "orders_count": 15,
  "lag_1_demand_tons": 145,
  "lag_7_demand_tons": 139,
  "lag_28_demand_tons": 151,
  "rolling_7_mean": 143.5,
  "rolling_28_mean": 147.1
}
```

The endpoint validates the request through Pydantic, derives calendar features, loads the production model from MLflow and returns predicted demand in tons.

## POST /batch-predict

Upload a CSV containing the same feature columns. The response includes a `prediction_demand_tons` column.

## Production hardening checklist

- Add JWT/OIDC authentication.
- Add per-client rate limiting.
- Add request IDs and structured logs.
- Add Prometheus/OpenTelemetry metrics.
- Add explicit model version in response headers.
- Put the service behind TLS and a reverse proxy/API gateway.
