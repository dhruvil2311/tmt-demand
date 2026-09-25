from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone

import pandas as pd

from tmt_mlops.utils.config import load_config, load_params, root_path
from tmt_mlops.utils.logging import configure_logging

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = [
    "date", "sku", "region", "price_per_ton", "competitor_price_per_ton",
    "inventory_tons", "promotion", "holiday", "rainfall_mm", "temperature_c",
    "orders_count", "demand_tons"
]

@dataclass
class ValidationResult:
    passed: bool
    errors: list[str]
    warnings: list[str]


def validate_dataframe(df: pd.DataFrame, params: dict) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []
    missing = sorted(set(REQUIRED_COLUMNS) - set(df.columns))
    if missing:
        errors.append(f"Missing required columns: {missing}")
        return ValidationResult(False, errors, warnings)

    max_missing = float(params["validation"]["max_missing_fraction"])
    for col in REQUIRED_COLUMNS:
        frac = float(df[col].isna().mean())
        if frac > max_missing:
            errors.append(f"Column {col} missing fraction {frac:.3f} exceeds {max_missing:.3f}")

    if df.duplicated(subset=["date", "sku", "region"]).any():
        errors.append("Duplicate business keys found for (date, sku, region)")

    dates = pd.to_datetime(df["date"], errors="coerce")
    if dates.isna().any():
        errors.append("Invalid date values found")
    future_cutoff = pd.Timestamp.now(tz="UTC").tz_localize(None) + pd.Timedelta(days=int(params["validation"]["max_future_date_days"]))
    if pd.to_datetime(df["date"]).max() > future_cutoff:
        errors.append("Dataset contains dates too far in the future")

    for col, lower in params["validation"]["numeric_min"].items():
        if col in df and (df[col] < lower).any():
            errors.append(f"Column {col} violates minimum {lower}")
    for col, upper in params["validation"]["numeric_max"].items():
        if col in df and (df[col] > upper).any():
            errors.append(f"Column {col} violates maximum {upper}")

    for col, bounds in params["validation"].get("distribution", {}).items():
        if col not in df:
            continue
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        mean = float(series.mean())
        p99 = float(series.quantile(0.99))
        if mean < float(bounds["mean_min"]) or mean > float(bounds["mean_max"]):
            errors.append(f"Column {col} mean {mean:.2f} violates configured distribution bounds")
        if p99 > float(bounds["p99_max"]):
            errors.append(f"Column {col} p99 {p99:.2f} exceeds configured distribution bound")

    if df["demand_tons"].nunique() < 20:
        warnings.append("Target has fewer than 20 unique values")
    if len(df) < 1000:
        warnings.append("Dataset is unusually small for the training problem")

    return ValidationResult(not errors, errors, warnings)


def main() -> None:
    configure_logging()
    config = load_config()
    params = load_params()
    path = root_path(config["data"]["ingested_path"])
    df = pd.read_csv(path)
    result = validate_dataframe(df, params)
    logger.info("Validation timestamp: %s", datetime.now(timezone.utc).isoformat())
    for warning in result.warnings:
        logger.warning(warning)
    if not result.passed:
        for error in result.errors:
            logger.error(error)
        raise SystemExit(1)
    logger.info("Data validation PASSED")


if __name__ == "__main__":
    main()
