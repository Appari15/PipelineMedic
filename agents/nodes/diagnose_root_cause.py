import logging
from pathlib import Path
from typing import Dict, Any
from agents.state import DiagnosisState
from apps.api.services.ollama_client import OllamaClient

logger = logging.getLogger("pipelinemedic.agent")


def _load_prompt_template(filename: str) -> str:
    template_path = Path(__file__).parent.parent / "prompts" / filename
    if template_path.exists():
        return template_path.read_text()
    return ""


async def diagnose_root_cause(state: DiagnosisState) -> Dict[str, Any]:
    prompt_template = _load_prompt_template("diagnosis.txt")
    if not prompt_template:
        return _fallback_diagnosis(state)

    lineage_summary = _format_lineage(state.get("lineage"))
    recent_summary = _format_recent(state.get("recent_incidents"))

    prompt = prompt_template.format(
        asset=state.get("asset_fqn", "unknown"),
        raw_log=state.get("raw_log", "N/A"),
        lineage=lineage_summary,
        recent_incidents=recent_summary,
        question=state.get("question", "What is the root cause?"),
    )

    try:
        logger.info(f"Calling Ollama for diagnosis on asset: {state.get('asset_fqn')}")
        ollama = OllamaClient()
        response = await ollama.generate(
            prompt=prompt,
            system="You are a senior data engineer diagnosing pipeline failures.",
            temperature=0.1,
        )
        logger.info(f"Ollama response received: {response[:100]}...")

        confidence = 0.7 if len(response) > 200 else 0.4
        needs_review = confidence < 0.5

        lineage = state.get("lineage", {})
        upstream = lineage.get("upstream", [])
        sources = [state.get("asset_fqn", "")]
        for n in upstream[:5]:
            if isinstance(n, dict):
                sources.append(n.get("fqn", ""))
            else:
                sources.append(str(n))

        return {
            "root_cause": response,
            "confidence": confidence,
            "needs_human_review": needs_review,
            "sources": sources,
        }
    except Exception as e:
        logger.error(f"Ollama call failed: {e}")
        return _fallback_diagnosis(state)


def _fallback_diagnosis(state: DiagnosisState) -> Dict[str, Any]:
    raw_log = (state.get("raw_log") or "").lower()
    asset = state.get("asset_fqn", "")

    if "null" in raw_log and ("not_null" in raw_log or "violates" in raw_log):
        root = "Null values in source data violate NOT NULL constraints"
    elif "column" in raw_log and "does not exist" in raw_log:
        root = "Referenced column was dropped or renamed in upstream model"
    elif "permission" in raw_log:
        root = "Insufficient database permissions to execute query"
    elif "duplicate" in raw_log or "unique" in raw_log:
        root = "Duplicate key violations detected - likely upstream data quality issue"
    elif "cartesian" in raw_log:
        root = "Missing join condition causing cartesian product"
    else:
        root = "Pipeline failure - see raw log for details"

    return {
        "root_cause": root,
        "confidence": 0.5,
        "needs_human_review": True,
        "sources": [asset],
    }


def _format_lineage(lineage: dict | None) -> str:
    if not lineage:
        return "No lineage available."
    parts = []
    for direction in ("upstream", "downstream"):
        nodes = lineage.get(direction, [])
        names = []
        for n in nodes[:10]:
            if isinstance(n, dict):
                names.append(n.get("fqn", n.get("name", "?")))
            else:
                names.append(str(n))
        parts.append(f"{direction}: {', '.join(names) if names else 'none'}")
    return "\n".join(parts)


def _format_recent(incidents: list[dict] | None) -> str:
    if not incidents:
        return "No recent incidents."
    return "\n".join(
        f"- [{i.get('severity','?')}] {i.get('title','?')} ({i.get('created_at','')})"
        for i in incidents[:5]
    )
