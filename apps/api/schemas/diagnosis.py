from pydantic import BaseModel
from typing import Optional


class DiagnoseRequest(BaseModel):
    incident_id: Optional[str] = None
    asset_fqn: Optional[str] = None
    raw_log: Optional[str] = None
    question: Optional[str] = None


class DiagnoseResponse(BaseModel):
    run_id: str
    status: str


class DiagnosisResult(BaseModel):
    run_id: str
    status: str
    root_cause: Optional[str] = None
    blast_radius: Optional[list[dict]] = None
    recommended_fix: Optional[str] = None
    status_update_draft: Optional[str] = None
    confidence: Optional[float] = None
    sources: Optional[list[str]] = None


class ReplayRequest(BaseModel):
    asset_fqn: str
    change_type: str
    change_detail: dict


class ReplayResponse(BaseModel):
    run_id: str
    status: str


class ReplayResult(BaseModel):
    run_id: str
    status: str
    impacted_assets: list[dict]
    predicted_failures: list[dict]
    risk_score: float
    recommended_action: str
