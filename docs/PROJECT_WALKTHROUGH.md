# Project Walkthrough

## Business problem

A TMT distributor must balance three competing outcomes:

- avoid stock-outs;
- avoid unnecessary inventory;
- keep procurement aligned with near-term demand.

The model predicts daily demand at `(date, sku, region)` level.

## Step 1 — Baseline

The project first uses the mean historical demand as the baseline. This prevents the ML model from being considered successful merely because it produces numbers.

The evaluation file reports both baseline and model metrics.

## Step 2 — Feature engineering

The key ML features are lagged demand and rolling means. These are calculated with a one-period shift before the rolling window so the model does not see the current target.

Calendar features capture recurring weekly/monthly patterns.

## Step 3 — Validation gate

The validation stage runs before feature engineering/training. Intentionally setting `price_per_ton=-100` causes the pipeline to stop.

## Step 4 — MLflow

The training stage logs the candidate model. Evaluation attaches test and baseline metrics to the same run. Registration then creates a model version from the run artifact.

## Step 5 — Serving

FastAPI uses the registry alias. A new approved model can become active without rebuilding the service.

## Step 6 — Monitoring

Evidently compares a reference feature sample with current scoring data. A machine-readable result is consumed by the monitoring DAG.

## Step 7 — Automated retraining

The monitoring DAG triggers the training DAG when drift exceeds threshold. This is intentionally separated from model approval; retraining and promotion are not treated as the same governance event.

## What makes this an MLOps project

The differentiator is not the specific regressor. The project demonstrates lifecycle control around the model:

`data -> validation -> reproducibility -> training -> registry -> serving -> monitoring -> operations`
