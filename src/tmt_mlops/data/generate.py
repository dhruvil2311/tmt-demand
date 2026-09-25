from __future__ import annotations

import logging
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from tmt_mlops.utils.config import load_config, root_path
from tmt_mlops.utils.logging import configure_logging

logger = logging.getLogger(__name__)


def build_dataset(start="2022-01-01", end="2025-12-31", seed=42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(start=start, end=end, freq="D")
    skus = {
        "TMT_8MM": 0.95,
        "TMT_10MM": 1.10,
        "TMT_12MM": 1.35,
        "TMT_16MM": 1.55,
    }
    regions = {"Mumbai": 1.00, "Thane": 0.88, "NaviMumbai": 0.94}
    rows = []
    for sku, sku_factor in skus.items():
        for region, region_factor in regions.items():
            previous = 120 * sku_factor * region_factor
            for d in dates:
                doy = d.dayofyear
                dow = d.dayofweek
                seasonal = 1 + 0.16 * np.sin(2 * np.pi * doy / 365.25)
                weekend = 0.65 if dow >= 5 else 1.0
                monsoon = 0.80 if d.month in [6, 7, 8, 9] else 1.0
                price = 56000 + 2500 * np.sin(2 * np.pi * doy / 365.25) + rng.normal(0, 500)
                competitor = price + rng.normal(0, 600)
                promotion = int(rng.random() < 0.08)
                holiday = int((d.month == 10 and d.day in [2, 20]) or (d.month == 8 and d.day == 15))
                inventory = max(20, previous * rng.uniform(1.8, 3.4))
                rainfall = max(0, rng.normal(8 if d.month in [6,7,8,9] else 1.5, 5))
                temperature = 28 + 5 * np.sin(2 * np.pi * (doy - 80) / 365.25) + rng.normal(0, 1.2)
                orders = max(1, int(rng.poisson(9 * sku_factor * region_factor * weekend * monsoon)))
                price_effect = np.clip((56000 - price) / 12000, -0.2, 0.2)
                demand = (
                    115 * sku_factor * region_factor * seasonal * weekend * monsoon
                    + 2.8 * orders
                    + 28 * promotion
                    - 0.0020 * price
                    + 0.0014 * competitor
                    + 0.008 * inventory
                    + price_effect * 18
                    + rng.normal(0, 11)
                    + 0.06 * previous
                )
                demand = max(5, demand)
                previous = demand
                rows.append(
                    {
                        "date": d.date().isoformat(),
                        "sku": sku,
                        "region": region,
                        "price_per_ton": round(float(price), 2),
                        "competitor_price_per_ton": round(float(competitor), 2),
                        "inventory_tons": round(float(inventory), 2),
                        "promotion": promotion,
                        "holiday": holiday,
                        "rainfall_mm": round(float(rainfall), 2),
                        "temperature_c": round(float(temperature), 2),
                        "orders_count": orders,
                        "demand_tons": round(float(demand), 2),
                    }
                )
    return pd.DataFrame(rows)


def main() -> None:
    configure_logging()
    config = load_config()
    path: Path = root_path(config["data"]["raw_path"])
    path.parent.mkdir(parents=True, exist_ok=True)
    df = build_dataset(seed=config["project"]["random_seed"])
    df.to_csv(path, index=False)
    logger.info("Generated %s rows at %s", len(df), path)


if __name__ == "__main__":
    main()
