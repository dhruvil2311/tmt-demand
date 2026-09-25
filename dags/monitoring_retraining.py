from datetime import datetime

from airflow import DAG
from airflow.operators.python import BranchPythonOperator, PythonOperator
from airflow.operators.empty import EmptyOperator
from airflow.operators.trigger_dagrun import TriggerDagRunOperator

from tmt_mlops.inference.batch import run as run_batch
from tmt_mlops.monitoring.drift import run_drift_check


def batch_task():
    run_batch()


def decide_branch():
    result = run_drift_check()
    return "trigger_retraining" if result["drift_detected"] else "no_retraining"

with DAG(
    dag_id="tmt_monitor_and_retrain",
    start_date=datetime(2026, 1, 1),
    schedule="30 3 * * *",
    catchup=False,
    tags=["mlops", "monitoring", "retraining"],
) as dag:
    batch = PythonOperator(task_id="batch_inference", python_callable=batch_task)
    drift = PythonOperator(task_id="drift_check", python_callable=run_drift_check)
    branch = BranchPythonOperator(task_id="decide_retraining", python_callable=decide_branch)
    trigger = TriggerDagRunOperator(task_id="trigger_retraining", trigger_dag_id="tmt_ml_training_pipeline", wait_for_completion=False)
    no_retrain = EmptyOperator(task_id="no_retraining")
    batch >> drift >> branch
    branch >> trigger
    branch >> no_retrain
