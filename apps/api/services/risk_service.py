from typing import Optional


class RiskService:
    def __init__(self):
        self.change_severity_weights = {
            "model_removed": 1.0,
            "column_drop": 0.9,
            "column_type_change": 0.6,
            "dependency_added": 0.3,
        }

    async def score(
        self,
        change_type: str,
        downstream_count: int,
        agent_assessment: str = "",
    ) -> float:
        change_weight = self.change_severity_weights.get(change_type, 0.5)

        downstream_ratio = min(downstream_count / 10, 1.0)

        risk_level = 0.0
        if "HIGH" in agent_assessment.upper():
            risk_level = 1.0
        elif "MEDIUM" in agent_assessment.upper():
            risk_level = 0.5
        elif "LOW" in agent_assessment.upper():
            risk_level = 0.2

        score = (
            0.3 * change_weight +
            0.4 * downstream_ratio +
            0.3 * risk_level
        )

        return round(min(score, 1.0), 2)
