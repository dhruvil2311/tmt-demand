from __future__ import annotations

import logging
from datetime import datetime, timezone

import pandas as pd

from tmt_mlops.utils.config import load_config, root_path
from tmt_mlops.utils.logging import configure_logging

logger = logging.getLogger(__name__)


def main() -> None:
    configure_logging()
    config = load_config()
    raw = root_path(config["data"]["raw_path"])
    out = root_path(config["data"]["ingested_path"])
    df = pd.read_csv(raw, parse_dates=["date"])
    df["ingested_at_utc"] = datetime.now(timezone.utc).isoformat()
    df = df.sort_values(["sku", "region", "date"]).reset_index(drop=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    logger.info("Ingested %s rows", len(df))


if __name__ == "__main__":
    main()
