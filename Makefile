.PHONY: setup generate pipeline train evaluate register experiments test lint format up down api drift shifted bootstrap migrate health clean security

setup:
	python -m venv .venv
	.venv/bin/pip install -r requirements.txt
	.venv/bin/pip install -e .

generate:
	python -m tmt_mlops.data.generate

pipeline: generate
	python -m tmt_mlops.pipeline.ingest
	python -m tmt_mlops.pipeline.validate
	python -m tmt_mlops.pipeline.transform
	python -m tmt_mlops.model.train
	python -m tmt_mlops.model.evaluate
	python -m tmt_mlops.model.register

train:
	python -m tmt_mlops.model.train

evaluate:
	python -m tmt_mlops.model.evaluate

register:
	python -m tmt_mlops.model.register

experiments:
	python scripts/run_experiments.py --runs 10

test:
	pytest

lint:
	ruff check src tests scripts dags

format:
	ruff check --fix src tests scripts dags

up:
	docker compose up --build -d

down:
	docker compose down

bootstrap:
	docker compose run --rm api python scripts/bootstrap_demo.py

api:
	uvicorn tmt_mlops.api.main:app --reload --host 0.0.0.0 --port 8000

drift:
	python -m tmt_mlops.monitoring.drift

shifted:
	python scripts/make_shifted_data.py

migrate:
	alembic upgrade head

health:
	python scripts/healthcheck.py

security:
	bandit -r src -q
	pip-audit -r requirements.txt

clean:
	rm -rf .pytest_cache .ruff_cache
