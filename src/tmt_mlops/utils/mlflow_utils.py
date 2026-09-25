from __future__ import annotations

import os

import mlflow
from mlflow import MlflowClient


def normalize_mlflow_uri(uri: str) -> str:
    return uri if "://" in uri else f"http://{uri}"


def configure_mlflow(config: dict) -> MlflowClient:
    uri = os.getenv("MLFLOW_TRACKING_URI") or config["mlflow"]["tracking_uri"]
    uri = normalize_mlflow_uri(uri)
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment(config["mlflow"]["experiment_name"])
    return MlflowClient(tracking_uri=uri)
