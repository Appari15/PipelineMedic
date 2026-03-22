import logging
from typing import Dict, Any, List
from agents.state import DiagnosisState

logger = logging.getLogger("pipelinemedic.agent")


async def estimate_blast_radius(state: DiagnosisState) -> Dict[str, Any]:
    rc = state.get("root_cause") or "None"
    logger.info(f"estimate_blast_radius called. root_cause: {rc[:50]}")
    lineage = state.get("lineage", {})
    downstream = lineage.get("downstream", [])
    root_cause = state.get("root_cause", "")

    affected_assets: List[Dict[str, Any]] = []
    severity_scores = {"critical": 3, "high": 2, "medium": 1, "low": 0}

    severity_hints = {
        "null": "medium",
        "column": "high",
        "duplicate": "medium",
        "permission": "critical",
        "cartesian": "high",
        "type": "high",
        "memory": "critical",
    }

    base_severity = "medium"
    for hint, sev in severity_hints.items():
        if hint in root_cause.lower():
            base_severity = sev
            break

    for asset in downstream:
        if isinstance(asset, dict):
            fqn = asset.get("fqn", asset.get("name", ""))
        else:
            fqn = str(asset)
        if not fqn:
            continue

        affected_assets.append({
            "fqn": fqn,
            "impact_type": _classify_impact(fqn, root_cause),
            "severity": base_severity,
            "breakage_probability": 0.8 if base_severity in ("critical", "high") else 0.5,
        })

    if len(downstream) == 0:
        affected_assets.append({
            "fqn": state.get("asset_fqn", ""),
            "impact_type": "direct_failure",
            "severity": "critical",
            "breakage_probability": 1.0,
        })

    return {"blast_radius": affected_assets}


def _classify_impact(fqn: str, root_cause: str) -> str:
    fqn_lower = fqn.lower()
    if "stg" in fqn_lower:
        return "staging_affected"
    elif "fct" in fqn_lower:
        return "fact_table_impact"
    elif "dim" in fqn_lower:
        return "dimension_impact"
    elif "rpt" in fqn_lower:
        return "report_inaccuracy"
    else:
        return "downstream_impact"
