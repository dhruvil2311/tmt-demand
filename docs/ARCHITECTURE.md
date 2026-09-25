# Architecture

```text
                    +-----------------------+
                    |  ERP / CSV / Object   |
                    |       Storage         |
                    +-----------+-----------+
                                |
                                v
                         +--------------+
                         | DVC versioned|
                         | raw dataset  |
                         +------+-------+
                                |
                                v
                         +--------------+
                         |    Ingest    |
                         +------+-------+
                                |
                                v
                         +--------------+
                         |  Validation  |
                         | schema/range |
                         +------+-------+
                                |
                                v
                         +--------------+
                         | Feature Eng. |
                         | lags/windows |
                         +------+-------+
                                |
                                v
             +------------------+------------------+
             |                                     |
             v                                     v
      +-------------+                       +-------------+
      |   MLflow    |<------ Train --------| scikit-learn|
      | experiments |                       |   model     |
      +------+------+                       +-------------+
             |
             v
      +-------------+
      | ML Registry |
      | staging/prod|
      +------+------+ 
             |
       +-----+-----+
       |           |
       v           v
  +---------+  +----------+
  | FastAPI |  | Batch job|
  +----+----+  +----+-----+
       |            |
       +-----+------+ 
             v
        +-----------+
        | Evidently |
        | drift     |
        +-----+-----+
              |
      drift detected?
          /       \
        yes       no
        /           \
       v             v
 +-----------+   +---------+
 | Airflow   |   | healthy |
 | retrain   |   | state   |
 +-----------+   +---------+
```

## Design principles

### Reproducibility

Data and pipeline transformations are deterministic when the same input and parameters are supplied. Random seeds are explicit.

### Separation of concerns

Training, evaluation, serving and monitoring are separate modules. Airflow orchestrates them; it does not contain the business logic.

### Registry-first serving

The API resolves a production alias in MLflow instead of loading a local pickle. This allows model replacement without rebuilding the API image.

### Fail-closed validation

Invalid schema, missingness and out-of-range values stop training before model fitting.

### Drift-driven operations

Monitoring measures feature drift and writes a machine-readable decision. Airflow uses that decision to launch retraining.
