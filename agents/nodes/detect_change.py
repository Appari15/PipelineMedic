import logging
from pathlib import Path
from typing import Dict, Any, List
from agents.state import ReplayState

logger = logging.getLogger("pipelinemedic.agent")


async def detect_change_impact(state: ReplayState) -> Dict[str, Any]:
    change_type = state.get("change_type", "")
    change_detail = state.get("change_detail", {})
    downstream = state.get("downstream", [])

    impacted: List[Dict[str, Any]] = []
    failures: List[Dict[str, str]] = []

    for asset in downstream:
        if isinstance(asset, dict):
            fqn = asset.get("fqn", asset.get("name", ""))
        else:
            fqn = str(asset)
        if not fqn:
            continue

        impact, failure = _assess_impact(fqn, change_type, change_detail)
        if impact:
            impacted.append({"fqn": fqn, "impact_type": impact, "breakage_probability": 0.8})
        if failure:
            failures.append({"asset": fqn, "reason": failure})

    risk_level = _calculate_risk(change_type, len(impacted), len(failures))

    return {
        "impacted_assets": impacted,
        "predicted_failures": failures,
        "risk_assessment": risk_level,
    }


def _assess_impact(fqn: str, change_type: str, change_detail: dict) -> tuple:
    fqn_lower = fqn.lower()
    impact = None
    failure = None

    if change_type == "column_drop":
        col = change_detail.get("column", "")
        if col and col in fqn_lower:
            impact = "model_removed"
            failure = f"Referenced dropped column: {col}"
        elif "stg" in fqn_lower:
            impact = "staging_affected"

    elif change_type == "column_type_change":
        impact = "type_incompatibility"
        failure = "Type change may cause query failures"

    elif change_type == "model_removed":
        impact = "dependency_broken"
        failure = "Source model no longer exists"

    return impact, failure


def _calculate_risk(change_type: str, impacted_count: int, failure_count: int) -> str:
    if change_type == "model_removed" or failure_count > 3:
        return "HIGH"
    elif change_type == "column_drop" or impacted_count > 5:
        return "MEDIUM"
    else:
        return "LOW"
