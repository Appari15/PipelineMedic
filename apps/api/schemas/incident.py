from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum
from typing import Optional


class Severity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class IncidentCreate(BaseModel):
    title: str
    description: str
    severity: Severity = Severity.medium
    affected_asset: str = Field(..., description="Fully-qualified asset name, e.g. analytics.orders_daily")
    source: str = Field(default="manual", description="manual | dbt | airflow | alert")
    raw_log: Optional[str] = None


class IncidentResponse(BaseModel):
    id: str
    title: str
    severity: Severity
    affected_asset: str
    status: str
    created_at: datetime
    diagnosis_run_id: Optional[str] = None


class IncidentDetail(IncidentResponse):
    description: str
    raw_log: Optional[str] = None
    timeline: list[dict] = []
    diagnosis: Optional[dict] = None
