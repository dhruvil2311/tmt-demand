from __future__ import annotations

import io
import json
import logging
import os
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from tmt_mlops.api.schemas import PredictionRequest, PredictionResponse
from tmt_mlops.api.security import rate_limit, require_admin_access, require_api_access
from tmt_mlops.db.session import init_db
from tmt_mlops.observability.metrics import PREDICTION_LATENCY, PREDICTIONS, REQUESTS, prometheus_payload
from tmt_mlops.services.audit import record_event, record_prediction
from tmt_mlops.services.model_service import FEATURE_COLS, invalidate_model_cache, load_registry_model, load_serving_model, request_to_frame
from tmt_mlops.utils.config import load_config, root_path
from tmt_mlops.utils.logging import configure_logging

configure_logging()
logger = logging.getLogger(__name__)
config = load_config()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    record_event("service_started", "API service started", metadata={"version": "2.0.0"})
    yield
    record_event("service_stopped", "API service stopped")


app = FastAPI(
    title="TMT Demand Intelligence Platform",
    version="2.0.0",
    description="Production-style ML inference, monitoring and model lifecycle platform for TMT demand forecasting.",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    started = time.perf_counter()
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        REQUESTS.labels(request.method, request.url.path, str(response.status_code)).inc()
        return response
    except Exception:
        REQUESTS.labels(request.method, request.url.path, "500").inc()
        raise
    finally:
        elapsed = (time.perf_counter() - started) * 1000
        logger.info("request_id=%s method=%s path=%s latency_ms=%.2f", request_id, request.method, request.url.path, elapsed)


def _monitoring_payload() -> dict:
    path = root_path("data/monitoring/drift_result.json")
    if not path.exists():
        return {"status": "not_available", "message": "Run the monitoring pipeline first."}
    return json.loads(path.read_text(encoding="utf-8"))


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard():
    html_path = Path(__file__).resolve().parents[3] / "web" / "index.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.get("/reports/drift", response_class=HTMLResponse, tags=["monitoring"])
def drift_report():
    path = root_path("reports/drift_report.html")
    if not path.exists():
        return HTMLResponse("<h3>Drift report not available yet. Run monitoring pipeline first.</h3>", status_code=404)
    return HTMLResponse(path.read_text(encoding="utf-8"))


@app.get("/health/live", tags=["health"])
def liveness():
    return {"status": "alive", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/health/ready", tags=["health"])
def readiness():
    try:
        _, metadata = load_serving_model()
        return {"status": "ready", "model": metadata}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/health", tags=["health"])
def health():
    return {
        "status": "ok",
        "service": "tmt-demand-intelligence",
        "version": "2.0.0",
        "demo_mode": os.getenv("DEMO_MODE", "false").lower() == "true",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/v1/model", tags=["model"])
def model_info():
    try:
        _, meta = load_serving_model()
        return meta
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/v1/monitoring", tags=["monitoring"])
def monitoring():
    return _monitoring_payload()


@app.get("/api/v1/metrics", include_in_schema=False)
def metrics():
    payload, content_type = prometheus_payload()
    return Response(content=payload, media_type=content_type)


@app.post("/api/v1/model/reload", dependencies=[Depends(require_admin_access)], tags=["model"])
def reload_model():
    invalidate_model_cache()
    _, metadata = load_serving_model()
    record_event("model_cache_reloaded", "Serving model cache reloaded", metadata=metadata)
    return {"status": "reloaded", "model": metadata}


@app.post("/api/v1/predict", response_model=PredictionResponse, dependencies=[Depends(require_api_access)], tags=["inference"])
def predict(request: PredictionRequest, raw_request: Request):
    client_ip = raw_request.client.host if raw_request.client else "unknown"
    rate_limit(client_ip)
    started = time.perf_counter()
    request_id = raw_request.headers.get("X-Request-ID", str(uuid.uuid4()))
    try:
        model, metadata = load_serving_model()
        frame = request_to_frame(request)
        prediction = max(0.0, float(model.predict(frame)[0]))
        latency_ms = (time.perf_counter() - started) * 1000
        PREDICTIONS.labels("realtime").inc()
        PREDICTION_LATENCY.labels("realtime").observe(latency_ms / 1000)
        record_prediction(
            request_id=request_id,
            model_name=metadata["model_name"],
            model_alias=metadata["alias"],
            prediction=prediction,
            latency_ms=latency_ms,
            payload=request.model_dump(mode="json"),
        )
        return PredictionResponse(
            predicted_demand_tons=prediction,
            model_name=metadata["model_name"],
            model_alias=metadata["alias"],
            model_version=metadata["version"],
            request_id=request_id,
            latency_ms=round(latency_ms, 2),
        )
    except Exception as exc:
        logger.exception("Prediction failed")
        raise HTTPException(status_code=503, detail=f"Model unavailable: {exc}") from exc


@app.post("/api/v1/shadow-predict", dependencies=[Depends(require_api_access)], tags=["inference"])
def shadow_predict(request: PredictionRequest):
    """Compare production and staging aliases on the same request without changing traffic."""
    frame = request_to_frame(request)
    try:
        production_model, production_meta = load_registry_model("production")
        staging_model, staging_meta = load_registry_model("staging")
        production = max(0.0, float(production_model.predict(frame)[0]))
        staging = max(0.0, float(staging_model.predict(frame)[0]))
        return {
            "production": {"prediction": production, "model": production_meta},
            "staging": {"prediction": staging, "model": staging_meta},
            "absolute_difference_tons": abs(production - staging),
            "note": "Shadow prediction does not alter production traffic.",
        }
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Shadow models unavailable: {exc}") from exc


@app.post("/api/v1/batch-predict", dependencies=[Depends(require_api_access)], tags=["inference"])
async def batch_predict(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Upload a CSV file")
    content = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(content))
        missing = sorted(set(FEATURE_COLS) - set(df.columns))
        if missing:
            raise HTTPException(status_code=422, detail={"missing_columns": missing})
        model, metadata = load_serving_model()
        started = time.perf_counter()
        df["prediction_demand_tons"] = model.predict(df[FEATURE_COLS]).clip(min=0)
        latency_ms = (time.perf_counter() - started) * 1000
        PREDICTIONS.labels("batch").inc(len(df))
        PREDICTION_LATENCY.labels("batch").observe(latency_ms / 1000)
        return {
            "rows": df.to_dict(orient="records"),
            "row_count": len(df),
            "model": metadata,
            "latency_ms": round(latency_ms, 2),
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Batch prediction failed")
        raise HTTPException(status_code=503, detail=f"Batch prediction failed: {exc}") from exc


@app.get("/api/v1/demo/sample", tags=["demo"])
def demo_sample():
    path = root_path("examples/predict_request.json")
    if not path.exists():
        raise HTTPException(status_code=404, detail="Demo sample not packaged")
    return json.loads(path.read_text(encoding="utf-8"))
