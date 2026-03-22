import logging
from typing import Dict, Any
from agents.state import DiagnosisState

logger = logging.getLogger("pipelinemedic.agent")


async def human_review_gate(state: DiagnosisState) -> Dict[str, Any]:
    confidence = state.get("confidence", 0.0)
    root_cause = state.get("root_cause", "")

    if confidence < 0.5:
        logger.warning(f"Low confidence ({confidence}) diagnosis requires human review")
        return {
            "approved": False,
            "needs_human_review": True,
        }

    return {
        "approved": True,
        "needs_human_review": False,
    }
