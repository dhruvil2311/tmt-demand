from datetime import datetime
from airflow import DAG
from airflow.operators.bash import BashOperator

ENV = {
    "PYTHONPATH": "/opt/project/src",
    "ML_PROJECT_ROOT": "/opt/project",
    "MLFLOW_TRACKING_URI": "http://mlflow:5000",
}

with DAG(
    dag_id="tmt_ml_training_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule="0 2 * * *",
    catchup=False,
    tags=["mlops", "training", "tmt"],
) as dag:
    ingest = BashOperator(task_id="ingest", bash_command="python -m tmt_mlops.pipeline.ingest", env=ENV)
    validate = BashOperator(task_id="validate", bash_command="python -m tmt_mlops.pipeline.validate", env=ENV)
    transform = BashOperator(task_id="transform", bash_command="python -m tmt_mlops.pipeline.transform", env=ENV)
    train = BashOperator(task_id="train", bash_command="python -m tmt_mlops.model.train", env=ENV)
    evaluate = BashOperator(task_id="evaluate", bash_command="python -m tmt_mlops.model.evaluate", env=ENV)
    register = BashOperator(task_id="register", bash_command="python -m tmt_mlops.model.register", env=ENV)
    ingest >> validate >> transform >> train >> evaluate >> register
