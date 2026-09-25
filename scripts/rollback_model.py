from __future__ import annotations

import argparse
import os

import mlflow
from mlflow import MlflowClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Rollback production alias to a known-good model version.")
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
    model_name = os.getenv("MLFLOW_MODEL_NAME", "tmt-demand-forecast")
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient(tracking_uri=tracking_uri)
    client.set_registered_model_alias(model_name, "production", args.version)
    client.set_model_version_tag(model_name, args.version, "rollback_target", "true")
    print(f"Rolled production alias back to version {args.version}")


if __name__ == "__main__":
    main()
