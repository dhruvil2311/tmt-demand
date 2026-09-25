FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1     PIP_NO_CACHE_DIR=1     PYTHONPATH=/app/src

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends curl gcc libpq-dev && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY pyproject.toml README.md alembic.ini ./
COPY src ./src
COPY configs ./configs
COPY params.yaml dvc.yaml Makefile ./
COPY data ./data
COPY models ./models
COPY scripts ./scripts
COPY reports ./reports
COPY alembic ./alembic
COPY web ./web
COPY examples ./examples

RUN pip install -e . && useradd --create-home --uid 10001 appuser && chown -R appuser:appuser /app

USER appuser
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s CMD python scripts/healthcheck.py || exit 1
CMD ["uvicorn", "tmt_mlops.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
