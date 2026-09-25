from __future__ import annotations

from typing import Any

from tmt_mlops.db.models import PredictionAudit, SystemEvent
from tmt_mlops.db.session import get_session_factory


def record_prediction(
    *, request_id: str, model_name: str, model_alias: str, prediction: float,
    latency_ms: float, payload: dict[str, Any], source: str = "api"
) -> None:
    Session = get_session_factory()
    with Session.begin() as session:
        session.add(PredictionAudit(
            request_id=request_id,
            model_name=model_name,
            model_alias=model_alias,
            prediction=prediction,
            latency_ms=latency_ms,
            payload=payload,
            source=source,
        ))


def record_event(event_type: str, message: str, *, severity: str = "INFO", metadata: dict[str, Any] | None = None) -> None:
    Session = get_session_factory()
    with Session.begin() as session:
        session.add(SystemEvent(
            event_type=event_type,
            severity=severity,
            message=message,
            metadata_json=metadata or {},
        ))
