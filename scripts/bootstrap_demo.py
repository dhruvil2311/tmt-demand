from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("PYTHONPATH", str(ROOT / "src"))
os.environ.setdefault("MLFLOW_TRACKING_URI", "http://localhost:5000")
os.environ.setdefault("MLFLOW_EXPERIMENT_NAME", "tmt-demand-forecasting")
os.environ.setdefault("MLFLOW_MODEL_NAME", "tmt-demand-forecast")

STEPS = [
    [sys.executable, "-m", "tmt_mlops.data.generate"],
    [sys.executable, "-m", "tmt_mlops.pipeline.ingest"],
    [sys.executable, "-m", "tmt_mlops.pipeline.validate"],
    [sys.executable, "-m", "tmt_mlops.pipeline.transform"],
    [sys.executable, "-m", "tmt_mlops.model.train"],
    [sys.executable, "-m", "tmt_mlops.model.evaluate"],
    [sys.executable, "-m", "tmt_mlops.model.register"],
]


def main() -> None:
    for command in STEPS:
        print("$", " ".join(command))
        subprocess.run(command, cwd=ROOT, check=True)
    print("Demo bootstrap complete. Production alias is now available in MLflow.")


if __name__ == "__main__":
    main()
