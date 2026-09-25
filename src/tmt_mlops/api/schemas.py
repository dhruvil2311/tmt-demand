from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    date: date
    sku: str = Field(min_length=1, max_length=50)
    region: str = Field(min_length=1, max_length=50)
    price_per_ton: float = Field(ge=0, le=500000)
    competitor_price_per_ton: float = Field(ge=0, le=500000)
    inventory_tons: float = Field(ge=0, le=100000)
    promotion: int = Field(ge=0, le=1)
    holiday: int = Field(ge=0, le=1)
    rainfall_mm: float = Field(ge=0, le=2000)
    temperature_c: float = Field(ge=-30, le=60)
    orders_count: int = Field(ge=0, le=100000)
    lag_1_demand_tons: float = Field(ge=0, le=100000)
    lag_7_demand_tons: float = Field(ge=0, le=100000)
    lag_28_demand_tons: float = Field(ge=0, le=100000)
    rolling_7_mean: float = Field(ge=0, le=100000)
    rolling_28_mean: float = Field(ge=0, le=100000)


class PredictionResponse(BaseModel):
    predicted_demand_tons: float
    model_name: str
    model_alias: str
    model_version: str
    request_id: str
    latency_ms: float
