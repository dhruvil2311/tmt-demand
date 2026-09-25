from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / "data/raw/demand.csv"
df = pd.read_csv(path)
df["price_per_ton"] = -100
df.to_csv(path, index=False)
interim = ROOT / "data/interim/ingested.csv"
if interim.exists():
    ingested = pd.read_csv(interim)
    ingested["price_per_ton"] = -100
    ingested.to_csv(interim, index=False)
print(f"Corrupted {path} and ingested data: price_per_ton set to -100")
