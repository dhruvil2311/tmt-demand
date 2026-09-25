from __future__ import annotations

import logging

import pandas as pd

from tmt_mlops.utils.config import load_config, load_params, root_path
from tmt_mlops.utils.logging import configure_logging

logger = logging.getLogger(__name__)


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["day_of_week"] = df["date"].dt.dayofweek
    df["day_of_month"] = df["date"].dt.day
    df["month"] = df["date"].dt.month
    df["is_month_end"] = df["date"].dt.is_month_end.astype(int)
    group = df.sort_values(["sku", "region", "date"]).groupby(["sku", "region"], group_keys=False)
    df["lag_1_demand_tons"] = group["demand_tons"].shift(1)
    df["lag_7_demand_tons"] = group["demand_tons"].shift(7)
    df["lag_28_demand_tons"] = group["demand_tons"].shift(28)
    df["rolling_7_mean"] = group["demand_tons"].transform(lambda s: s.shift(1).rolling(7).mean())
    df["rolling_28_mean"] = group["demand_tons"].transform(lambda s: s.shift(1).rolling(28).mean())
    return df


def build_processed(df: pd.DataFrame):
    df = add_time_features(df)
    df = df.dropna(subset=["lag_28_demand_tons", "rolling_28_mean"]).sort_values("date")
    test_days = int(load_params()["split"]["test_days"])
    max_date = df["date"].max()
    cutoff = max_date - pd.Timedelta(days=test_days - 1)
    train = df[df["date"] < cutoff].copy()
    test = df[df["date"] >= cutoff].copy()
    feature_cols = [
        "sku", "region", "price_per_ton", "competitor_price_per_ton", "inventory_tons",
        "promotion", "holiday", "rainfall_mm", "temperature_c", "orders_count",
        "lag_1_demand_tons", "lag_7_demand_tons", "lag_28_demand_tons",
        "rolling_7_mean", "rolling_28_mean", "day_of_week", "day_of_month", "month", "is_month_end"
    ]
    inference = test[feature_cols + ["date"]].copy().tail(500)
    reference = train[feature_cols].copy().sample(min(2000, len(train)), random_state=42)
    return train, test, inference, reference, feature_cols


def main() -> None:
    configure_logging()
    config = load_config()
    inp = root_path(config["data"]["ingested_path"])
    df = pd.read_csv(inp, parse_dates=["date"])
    train, test, inference, reference, feature_cols = build_processed(df)
    paths = config["data"]
    for key, frame in [
        ("processed_train_path", train),
        ("processed_test_path", test),
        ("inference_input_path", inference),
        ("reference_features_path", reference),
    ]:
        path = root_path(paths[key])
        path.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(path, index=False)
    logger.info("Train=%s, Test=%s, Features=%s", len(train), len(test), feature_cols)


if __name__ == "__main__":
    main()
