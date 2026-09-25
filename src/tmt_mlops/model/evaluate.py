from __future__ import annotations

import json
import logging
from pathlib import Path

import joblib
import mlflow
import pandas as pd

from tmt_mlops.utils.config import load_config, root_path
from tmt_mlops.utils.logging import configure_logging
from tmt_mlops.utils.metrics import regression_metrics
from tmt_mlops.utils.mlflow_utils import normalize_mlflow_uri

logger = logging.getLogger(__name__)

FEATURE_COLS = [
    "sku", "region", "price_per_ton", "competitor_price_per_ton", "inventory_tons",
    "promotion", "holiday", "rainfall_mm", "temperature_c", "orders_count",
    "lag_1_demand_tons", "lag_7_demand_tons", "lag_28_demand_tons", "rolling_7_mean",
    "rolling_28_mean", "day_of_week", "day_of_month", "month", "is_month_end"
]


def main() -> None:
    configure_logging()
    config = load_config()
    test_df = pd.read_csv(root_path(config["data"]["processed_test_path"]))
    model = joblib.load(root_path("models/candidate.joblib"))
    y = test_df[config["data"]["target"]]
    preds = model.predict(test_df[FEATURE_COLS])
    metrics = regression_metrics(y, preds)
    baseline_pred = [float(pd.read_csv(root_path(config["data"]["processed_train_path"]))[config["data"]["target"]].mean())] * len(y)
    baseline = regression_metrics(y, baseline_pred)
    result = {"model": metrics, "baseline": baseline, "improvement_rmse_pct": float((baseline["rmse"] - metrics["rmse"]) / baseline["rmse"] * 100)}
    out = root_path("reports/evaluation.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")

    run_id = root_path("models/run_id.txt").read_text(encoding="utf-8").strip()
    mlflow.set_tracking_uri(normalize_mlflow_uri(config["mlflow"]["tracking_uri"]))
    with mlflow.start_run(run_id=run_id):
        mlflow.log_metrics({f"test_{k}": v for k, v in metrics.items()})
        mlflow.log_metrics({f"baseline_{k}": v for k, v in baseline.items()})
        mlflow.log_metric("improvement_rmse_pct", result["improvement_rmse_pct"])
        mlflow.log_artifact(str(out))
    logger.info("Evaluation: %s", json.dumps(result))


if __name__ == "__main__":
    main()
