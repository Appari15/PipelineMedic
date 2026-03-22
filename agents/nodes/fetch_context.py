from typing import Dict, Any
from agents.state import DiagnosisState
from apps.api.services.lineage_service import LineageService
from apps.api.services.incident_service import IncidentService


async def fetch_context(state: DiagnosisState) -> Dict[str, Any]:
    lineage_svc = LineageService()
    incident_svc = IncidentService()

    result = {}

    if state.get("asset_fqn"):
        try:
            lineage = await lineage_svc.get_lineage(state["asset_fqn"])
            result["lineage"] = lineage
        except Exception:
            result["lineage"] = {"upstream": [], "downstream": []}

        try:
            recent = await incident_svc.recent_for_asset(state["asset_fqn"], limit=5)
            result["recent_incidents"] = recent
        except Exception:
            result["recent_incidents"] = []

    return result
