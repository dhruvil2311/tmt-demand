from __future__ import annotations

import argparse
import logging
from pathlib import Path

import mlflow
import pandas as pd

from tmt_mlops.utils.config import load_config, root_path
from tmt_mlops.utils.logging import configure_logging
from tmt_mlops.utils.mlflow_utils import normalize_mlflow_uri

logger = logging.getLogger(__name__)

FEATURE_COLS = [
    "sku", "region", "price_per_ton", "competitor_price_per_ton", "inventory_tons",
    "promotion", "holiday", "rainfall_mm", "temperature_c", "orders_count",
    "lag_1_demand_tons", "lag_7_demand_tons", "lag_28_demand_tons", "rolling_7_mean",
    "rolling_28_mean", "day_of_week", "day_of_month", "month", "is_month_end"
]


def load_production_model(config):
    mlflow.set_tracking_uri(normalize_mlflow_uri(config["mlflow"]["tracking_uri"]))
    uri = f"models:/{config['mlflow']['registered_model_name']}@{config['mlflow']['production_alias']}"
    return mlflow.pyfunc.load_model(uri)


def run(input_path: Path | None = None, output_path: Path | None = None) -> pd.DataFrame:
    config = load_config()
    input_path = input_path or root_path(config["data"]["inference_input_path"])
    output_path = output_path or root_path("data/monitoring/batch_predictions.csv")
    df = pd.read_csv(input_path)
    model = load_production_model(config)
    df["prediction_demand_tons"] = model.predict(df[FEATURE_COLS])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    current_features_path = root_path(config["data"]["shifted_monitoring_path"])
    current_features_path.parent.mkdir(parents=True, exist_ok=True)
    df[FEATURE_COLS].to_csv(current_features_path, index=False)
    return df


def main() -> None:
    configure_logging()
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=None)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()
    run(root_path(args.input) if args.input else None, root_path(args.output) if args.output else None)
    logger.info("Batch inference complete")


if __name__ == "__main__":
    main()
