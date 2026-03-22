from typing import TypedDict, Optional, Annotated
from langgraph.graph.message import add_messages


class DiagnosisState(TypedDict):
    asset_fqn: str
    raw_log: Optional[str]
    question: Optional[str]
    incident: Optional[dict]

    lineage: Optional[dict]
    recent_incidents: Optional[list[dict]]
    schema_info: Optional[dict]

    messages: Annotated[list, add_messages]
    root_cause: Optional[str]
    blast_radius: Optional[list[dict]]
    recommended_fix: Optional[str]
    status_update_draft: Optional[str]
    confidence: Optional[float]
    sources: Optional[list[str]]

    needs_human_review: bool
    approved: bool


class ReplayState(TypedDict):
    asset_fqn: str
    change_type: str
    change_detail: dict
    downstream: list[dict]
    downstream_count: int

    messages: Annotated[list, add_messages]
    impacted_assets: Optional[list[dict]]
    predicted_failures: Optional[list[dict]]
    risk_assessment: Optional[str]
    recommended_action: Optional[str]
