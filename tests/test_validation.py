import pandas as pd
from tmt_mlops.pipeline.validate import validate_dataframe
from tmt_mlops.utils.config import load_params


def valid_df():
    return pd.DataFrame({
        "date": ["2025-01-01"], "sku": ["TMT_8MM"], "region": ["Mumbai"],
        "price_per_ton": [55000], "competitor_price_per_ton": [55200], "inventory_tons": [500],
        "promotion": [0], "holiday": [0], "rainfall_mm": [0], "temperature_c": [28],
        "orders_count": [12], "demand_tons": [120]
    })


def test_negative_price_fails():
    df = valid_df()
    df.loc[0, "price_per_ton"] = -1
    result = validate_dataframe(df, load_params())
    assert not result.passed


def test_missing_column_fails():
    df = valid_df().drop(columns=["sku"])
    result = validate_dataframe(df, load_params())
    assert not result.passed
