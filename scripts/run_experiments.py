from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run reproducible MLflow hyperparameter experiments.")
    parser.add_argument("--runs", type=int, default=10)
    args = parser.parse_args()
    configs = [
        (0.04, 150), (0.06, 180), (0.08, 200), (0.08, 250), (0.10, 200),
        (0.12, 220), (0.05, 300), (0.07, 320), (0.09, 280), (0.11, 260),
    ]
    rows: list[dict] = []
    for i in range(args.runs):
        lr, max_iter = configs[i % len(configs)]
        env = os.environ.copy()
        env["EXPERIMENT_LR"] = str(lr)
        env["EXPERIMENT_MAX_ITER"] = str(max_iter)
        env["EXPERIMENT_NAME_SUFFIX"] = f"exp_{i+1:02d}"
        subprocess.run(["python", "-m", "tmt_mlops.model.train"], cwd=ROOT, env=env, check=True)
        subprocess.run(["python", "-m", "tmt_mlops.model.evaluate"], cwd=ROOT, env=env, check=True)
        evaluation = json.loads((ROOT / "reports/evaluation.json").read_text())
        rows.append({
            "experiment": i + 1,
            "learning_rate": lr,
            "max_iter": max_iter,
            "rmse": evaluation["model"]["rmse"],
            "mae": evaluation["model"]["mae"],
            "r2": evaluation["model"]["r2"],
            "baseline_rmse": evaluation["baseline"]["rmse"],
            "improvement_rmse_pct": evaluation["improvement_rmse_pct"],
        })
        print(f"completed experiment {i + 1}/{args.runs}: lr={lr}, max_iter={max_iter}")
    out = ROOT / "reports/experiment_comparison.csv"
    pd.DataFrame(rows).sort_values("rmse").to_csv(out, index=False)
    print(f"Comparison written to {out}")


if __name__ == "__main__":
    main()
