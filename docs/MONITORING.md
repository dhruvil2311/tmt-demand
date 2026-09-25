# Monitoring and Drift

## What is monitored

The monitoring stage compares a reference feature distribution against current batch input data. The batch inference task writes the latest scoring features to `data/monitoring/current_features.csv`; the demo shift script can deliberately perturb that file. It includes price, inventory, order volume, weather, lagged demand and calendar features.

## Demo

Generate shifted data:

```bash
python scripts/make_shifted_data.py
python -m tmt_mlops.monitoring.drift
```

Outputs:

- `reports/drift_report.html` — Evidently report;
- `data/monitoring/drift_result.json` — automation-friendly decision.

The decision contains `drift_share`, `threshold` and `drift_detected`.

## Retraining flow

Airflow DAG: `tmt_monitor_and_retrain`

```text
batch inference
     |
     v
drift check
     |
     +---- no drift ---> stop
     |
     +---- drift ------> trigger training DAG
```

## Important distinction

Data drift is not the same thing as model failure. A distribution change is a trigger for investigation/retraining, not proof that the model is inaccurate. Production monitoring should also compare actual outcomes against predictions once labels arrive.

## Recommended production additions

- prediction latency;
- error rate;
- request volume;
- prediction distribution;
- realized MAE/RMSE after labels arrive;
- segment-level metrics by SKU and region;
- alert routing to Slack/email/PagerDuty;
- model performance degradation thresholds separate from drift thresholds.
