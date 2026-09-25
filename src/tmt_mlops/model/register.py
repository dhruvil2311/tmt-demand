from __future__ import annotations

import json
import logging

import mlflow
from mlflow import MlflowClient

from tmt_mlops.utils.config import load_config, root_path
from tmt_mlops.utils.logging import configure_logging
from tmt_mlops.utils.mlflow_utils import normalize_mlflow_uri

logger = logging.getLogger(__name__)


def current_production_metric(client: MlflowClient, model_name: str) -> float | None:
    try:
        version = client.get_model_version_by_alias(model_name, "production")
        run = client.get_run(version.run_id)
        return run.data.metrics.get("test_rmse")
    except Exception:
        return None


def main() -> None:
    configure_logging()
    config = load_config()
    mlflow.set_tracking_uri(normalize_mlflow_uri(config["mlflow"]["tracking_uri"]))
    client = MlflowClient()
    model_name = config["mlflow"]["registered_model_name"]
    run_id = root_path("models/run_id.txt").read_text(encoding="utf-8").strip()
    evaluation = json.loads(root_path("reports/evaluation.json").read_text(encoding="utf-8"))

    try:
        client.get_registered_model(model_name)
    except Exception:
        client.create_registered_model(model_name)

    model_uri = f"runs:/{run_id}/model"
    mv = client.create_model_version(name=model_name, source=model_uri, run_id=run_id)
    client.set_registered_model_alias(model_name, "staging", mv.version)
    client.set_model_version_tag(model_name, mv.version, "validation_status", "passed")
    client.set_model_version_tag(model_name, mv.version, "deployment_candidate", "true")

    candidate_rmse = float(evaluation["model"]["rmse"])
    prod_rmse = current_production_metric(client, model_name)
    promoted = prod_rmse is None or candidate_rmse < prod_rmse
    if promoted:
        client.set_registered_model_alias(model_name, "production", mv.version)
        client.set_model_version_tag(model_name, mv.version, "promotion_status", "approved")
        logger.info("Promoted version %s to production", mv.version)
    else:
        logger.info("Kept current production model; candidate RMSE %.4f >= %.4f", candidate_rmse, prod_rmse)

    logger.info("Registry complete: staging=%s, production=%s", mv.version, promoted)


if __name__ == "__main__":
    main()
