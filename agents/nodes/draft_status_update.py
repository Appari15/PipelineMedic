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


async def draft_status_update(state: DiagnosisState) -> Dict[str, Any]:
    logger.info("draft_status_update called")
    prompt_template = _load_prompt_template("status_update.txt")
    incident = state.get("incident", {})
    root_cause = state.get("root_cause", "under investigation")
    asset = state.get("asset_fqn", "")

    title = incident.get("title", "Pipeline failure")
    severity = incident.get("severity", "medium")

    if prompt_template:
        prompt = prompt_template.format(
            incident_title=title,
            severity=severity,
            affected_asset=asset,
            root_cause=root_cause,
        )
        try:
            ollama = OllamaClient()
            response = await ollama.generate(
                prompt=prompt,
                system="You are drafting incident status updates for a data platform team.",
                temperature=0.2,
            )
            return {"status_update_draft": response}
        except Exception as e:
            logger.error(f"Ollama status update generation failed: {e}")

    return {"status_update_draft": _fallback_status_update(title, severity, asset, root_cause)}


def _fallback_status_update(title: str, severity: str, asset: str, root_cause: str) -> str:
    severity_emoji = {"critical": ":red_circle:", "high": ":orange_circle:", "medium": ":large_yellow_circle:", "low": ":large_blue_circle:"}

    return f"""{severity_emoji.get(severity, ":large_blue_circle:")} **{title}**

:chart_with_upwards_trend: *Status*: Investigating
:storage: *Affected*: `{asset}`
:mag_right: *Root cause*: {root_cause}

We'll update within 2 hours.
"""
