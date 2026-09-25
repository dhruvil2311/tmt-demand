from __future__ import annotations

import logging
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from tmt_mlops.observability.metrics import MODEL_LOADS
from tmt_mlops.utils.config import load_config, root_path

logger = logging.getLogger(__name__)

FEATURE_COLS = [
    "sku", "region", "price_per_ton", "competitor_price_per_ton", "inventory_tons",
    "promotion", "holiday", "rainfall_mm", "temperature_c", "orders_count",
    "lag_1_demand_tons", "lag_7_demand_tons", "lag_28_demand_tons", "rolling_7_mean",
    "rolling_28_mean", "day_of_week", "day_of_month", "month", "is_month_end"
]


def request_to_frame(req) -> pd.DataFrame:
    d = req.model_dump()
    ts = pd.Timestamp(d.pop("date"))
    d["day_of_week"] = int(ts.dayofweek)
    d["day_of_month"] = int(ts.day)
    d["month"] = int(ts.month)
    d["is_month_end"] = int(ts.is_month_end)
    return pd.DataFrame([d])[FEATURE_COLS]


def _tracking_uri() -> str:
    cfg = load_config()
    value = os.getenv("MLFLOW_TRACKING_URI") or cfg["mlflow"]["tracking_uri"]
    if value and "://" not in value:
        value = "http://" + value
    return value


def _model_name() -> str:
    cfg = load_config()
    return os.getenv("MLFLOW_MODEL_NAME") or cfg["mlflow"]["registered_model_name"]


def _alias() -> str:
    cfg = load_config()
    return os.getenv("MLFLOW_PRODUCTION_ALIAS", cfg["mlflow"]["production_alias"])


def _fallback_path() -> Path:
    configured = os.getenv("DEMO_FALLBACK_MODEL", "models/candidate.joblib")
    return root_path(configured)


@lru_cache(maxsize=1)
def load_serving_model() -> tuple[Any, dict[str, Any]]:
    tracking_uri = _tracking_uri()
    model_name = _model_name()
    alias = _alias()
    model_uri = f"models:/{model_name}@{alias}"
    try:
        import mlflow
        from mlflow import MlflowClient
        mlflow.set_tracking_uri(tracking_uri)
        model = mlflow.pyfunc.load_model(model_uri)
        client = MlflowClient(tracking_uri=tracking_uri)
        version = client.get_model_version_by_alias(model_name, alias)
        MODEL_LOADS.labels("registry").inc()
        return model, {
            "source": "mlflow_registry",
            "model_uri": model_uri,
            "version": str(version.version),
            "run_id": version.run_id,
            "alias": alias,
            "model_name": model_name,
        }
    except Exception as exc:
        fallback = _fallback_path()
        if os.getenv("ALLOW_DEMO_FALLBACK", "true").lower() == "true" and fallback.exists():
            logger.warning("MLflow model unavailable; using demo fallback %s: %s", fallback, exc)
            MODEL_LOADS.labels("demo_fallback").inc()
            return joblib.load(fallback), {
                "source": "bundled_demo_fallback",
                "model_uri": str(fallback),
                "version": "demo",
                "run_id": "demo",
                "alias": alias,
                "model_name": model_name,
            }
        MODEL_LOADS.labels("error").inc()
        raise RuntimeError(f"No production model available from MLflow: {exc}") from exc


def load_registry_model(alias: str) -> tuple[Any, dict[str, Any]]:
    tracking_uri = _tracking_uri()
    model_name = _model_name()
    import mlflow
    from mlflow import MlflowClient
    mlflow.set_tracking_uri(tracking_uri)
    model_uri = f"models:/{model_name}@{alias}"
    model = mlflow.pyfunc.load_model(model_uri)
    client = MlflowClient(tracking_uri=tracking_uri)
    version = client.get_model_version_by_alias(model_name, alias)
    return model, {
        "source": "mlflow_registry",
        "model_uri": model_uri,
        "version": str(version.version),
        "run_id": version.run_id,
        "alias": alias,
        "model_name": model_name,
    }


def invalidate_model_cache() -> None:
    load_serving_model.cache_clear()
