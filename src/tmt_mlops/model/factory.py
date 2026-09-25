from __future__ import annotations

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


def build_pipeline(params: dict) -> Pipeline:
    categorical = ["sku", "region"]
    numeric = [
        "price_per_ton", "competitor_price_per_ton", "inventory_tons", "promotion", "holiday",
        "rainfall_mm", "temperature_c", "orders_count", "lag_1_demand_tons", "lag_7_demand_tons",
        "lag_28_demand_tons", "rolling_7_mean", "rolling_28_mean", "day_of_week", "day_of_month",
        "month", "is_month_end"
    ]
    prep = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical),
            ("num", "passthrough", numeric),
        ],
        remainder="drop",
    )
    m = params["model"]
    model = HistGradientBoostingRegressor(
        learning_rate=float(m["learning_rate"]),
        max_iter=int(m["max_iter"]),
        max_leaf_nodes=int(m["max_leaf_nodes"]),
        l2_regularization=float(m["l2_regularization"]),
        random_state=int(m["random_state"]),
    )
    return Pipeline([("prep", prep), ("model", model)])
