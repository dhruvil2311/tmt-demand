from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / "data/processed/inference_input.csv"
out = ROOT / "data/monitoring/current_features.csv"
df = pd.read_csv(source).copy()
rng = np.random.default_rng(123)
df["price_per_ton"] *= 1.12
df["competitor_price_per_ton"] *= 1.10
df["inventory_tons"] *= 0.55
df["orders_count"] = np.maximum(0, (df["orders_count"] * 1.45 + rng.normal(0, 2, len(df))).round()).astype(int)
df["rainfall_mm"] *= 1.8
out.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(out, index=False)
print(f"Wrote intentionally shifted data to {out}")
