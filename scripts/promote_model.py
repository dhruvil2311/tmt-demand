from __future__ import annotations

import argparse
import os

import mlflow
from mlflow import MlflowClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Promote a registered model version through aliases.")
    parser.add_argument("--version", required=True)
    parser.add_argument("--alias", default="production")
    args = parser.parse_args()
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
    model_name = os.getenv("MLFLOW_MODEL_NAME", "tmt-demand-forecast")
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient(tracking_uri=tracking_uri)
    client.set_registered_model_alias(model_name, args.alias, args.version)
    client.set_model_version_tag(model_name, args.version, "promotion_status", "approved")
    print(f"{model_name} version {args.version} -> @{args.alias}")


if __name__ == "__main__":
    main()
