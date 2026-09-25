from __future__ import annotations

import json
import logging
from typing import Any

import numpy as np
import pandas as pd
from evidently.metric_preset import DataDriftPreset
from evidently.report import Report
from scipy.stats import ks_2samp

from tmt_mlops.utils.config import load_config, root_path
from tmt_mlops.utils.logging import configure_logging

logger = logging.getLogger(__name__)

NUMERIC_FEATURES = [
    "price_per_ton", "competitor_price_per_ton", "inventory_tons", "rainfall_mm",
    "temperature_c", "orders_count", "lag_1_demand_tons", "lag_7_demand_tons",
    "lag_28_demand_tons", "rolling_7_mean", "rolling_28_mean",
]
CATEGORICAL_FEATURES = ["promotion", "holiday", "day_of_week", "day_of_month", "month", "is_month_end", "sku", "region"]


def _numeric_drift(reference: pd.Series, current: pd.Series) -> tuple[bool, float]:
    ref = pd.to_numeric(reference, errors="coerce").dropna().to_numpy()
    cur = pd.to_numeric(current, errors="coerce").dropna().to_numpy()
    if len(ref) < 2 or len(cur) < 2:
        return False, 1.0
    stat, p_value = ks_2samp(ref, cur)
    return bool(p_value < 0.05), float(p_value)


def _categorical_drift(reference: pd.Series, current: pd.Series) -> tuple[bool, float]:
    ref_dist = reference.astype(str).value_counts(normalize=True)
    cur_dist = current.astype(str).value_counts(normalize=True)
    categories = sorted(set(ref_dist.index) | set(cur_dist.index))
    distance = max(abs(float(ref_dist.get(c, 0.0)) - float(cur_dist.get(c, 0.0))) for c in categories)
    return distance > 0.10, float(1.0 - distance)


def run_drift_check() -> dict[str, Any]:
    config = load_config()
    reference_path = root_path(config["data"]["reference_features_path"])
    current_path = root_path(config["data"]["shifted_monitoring_path"])
    reference = pd.read_csv(reference_path)
    current = pd.read_csv(current_path)

    # Evidently produces the human-readable data-drift report.
    report = Report(metrics=[DataDriftPreset()])
    report.run(reference_data=reference, current_data=current)
    report_html = root_path("reports/drift_report.html")
    report_html.parent.mkdir(parents=True, exist_ok=True)
    report.save_html(str(report_html))

    feature_results: dict[str, dict[str, Any]] = {}
    for col in [c for c in NUMERIC_FEATURES + CATEGORICAL_FEATURES if c in reference.columns and c in current.columns]:
        if col in NUMERIC_FEATURES:
            drifted, significance = _numeric_drift(reference[col], current[col])
            feature_results[col] = {"drifted": drifted, "p_value": significance}
        else:
            drifted, similarity = _categorical_drift(reference[col], current[col])
            feature_results[col] = {"drifted": drifted, "distribution_similarity": similarity}

    total = len(feature_results)
    drifted_count = sum(1 for v in feature_results.values() if v["drifted"])
    share = drifted_count / total if total else 0.0
    threshold = float(config["monitoring"]["drift_share_threshold"])
    payload = {
        "drifted_features": drifted_count,
        "total_features": total,
        "drift_share": float(share),
        "threshold": threshold,
        "drift_detected": bool(share >= threshold),
        "feature_results": feature_results,
        "evidently_report": str(report_html),
    }
    result_path = root_path("data/monitoring/drift_result.json")
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    logger.info("Drift result: %s", payload)
    return payload


def main() -> None:
    configure_logging()
    result = run_drift_check()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
