FROM apache/airflow:2.10.5-python3.11
USER root
RUN apt-get update && apt-get install -y --no-install-recommends gcc libpq-dev && rm -rf /var/lib/apt/lists/*
USER airflow
COPY --chown=airflow:root docker/airflow/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY --chown=airflow:root pyproject.toml README.md /opt/project/
COPY --chown=airflow:root src /opt/project/src
COPY --chown=airflow:root configs /opt/project/configs
COPY --chown=airflow:root params.yaml dvc.yaml /opt/project/
COPY --chown=airflow:root dags /opt/airflow/dags
COPY --chown=airflow:root scripts /opt/project/scripts
COPY --chown=airflow:root data /opt/project/data
COPY --chown=airflow:root models /opt/project/models
COPY --chown=airflow:root reports /opt/project/reports

WORKDIR /opt/project
RUN pip install --no-deps -e .

ENV PYTHONPATH=/opt/project/src
