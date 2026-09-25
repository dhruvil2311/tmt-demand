import pandas as pd
from tmt_mlops.pipeline.transform import add_time_features


def test_lags_are_created():
    rows = []
    for i, dt in enumerate(pd.date_range("2025-01-01", periods=35, freq="D")):
        rows.append({
            "date": dt.date().isoformat(), "sku": "TMT_8MM", "region": "Mumbai",
            "price_per_ton": 55000, "competitor_price_per_ton": 55200, "inventory_tons": 500,
            "promotion": 0, "holiday": 0, "rainfall_mm": 0, "temperature_c": 28,
            "orders_count": 10, "demand_tons": 100+i
        })
    df = add_time_features(pd.DataFrame(rows))
    assert "lag_28_demand_tons" in df.columns
    assert df["lag_28_demand_tons"].iloc[-1] == 106
