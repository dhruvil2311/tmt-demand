from __future__ import annotations

from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

REQUESTS = Counter("tmt_api_requests_total", "Total API requests", ["method", "path", "status"])
PREDICTIONS = Counter("tmt_predictions_total", "Total predictions", ["source"])
PREDICTION_LATENCY = Histogram("tmt_prediction_latency_seconds", "Prediction latency", ["source"])
MODEL_LOADS = Counter("tmt_model_loads_total", "Model load attempts", ["result"])


def prometheus_payload() -> tuple[bytes, str]:
    return generate_latest(), CONTENT_TYPE_LATEST
