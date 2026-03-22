import logging
from pathlib import Path
from typing import Dict, Any
from agents.state import DiagnosisState, ReplayState
from apps.api.services.ollama_client import OllamaClient

logger = logging.getLogger("pipelinemedic.agent")


def _load_prompt_template(filename: str) -> str:
    template_path = Path(__file__).parent.parent / "prompts" / filename
    if template_path.exists():
        return template_path.read_text()
    return ""


async def propose_fix(state: DiagnosisState) -> Dict[str, Any]:
    logger.info("propose_fix called")
    prompt_template = _load_prompt_template("fix_plan.txt")
    root_cause = state.get("root_cause", "unknown")
    blast_radius = state.get("blast_radius", [])
    asset = state.get("asset_fqn", "")

    if prompt_template:
        prompt = prompt_template.format(
            root_cause=root_cause,
            blast_radius=_format_blast_radius(blast_radius),
            asset=asset,
        )
        try:
            ollama = OllamaClient()
            response = await ollama.generate(
                prompt=prompt,
                system="You are a senior data engineer proposing fixes.",
                temperature=0.1,
            )
            return {"recommended_fix": response}
        except Exception as e:
            logger.error(f"Ollama fix generation failed: {e}")

    return {"recommended_fix": _fallback_fix(root_cause, blast_radius)}


async def replay_propose_fix(state: ReplayState) -> Dict[str, Any]:
    return {"recommended_action": _fallback_replay_fix(state)}


def _format_blast_radius(blast_radius: list) -> str:
    if not blast_radius:
        return "No downstream assets affected"
    return "\n".join([f"- {a.get('fqn', 'unknown')}: {a.get('impact_type', 'unknown')}" for a in blast_radius[:10]])


def _fallback_fix(root_cause: str, blast_radius: list) -> str:
    root_lower = root_cause.lower()

    if "null" in root_lower:
        fix = """## Recommended Fix

1. **Immediate**: Add NULL handling in source query:
   ```sql
   COALESCE(column_name, 'default_value') AS column_name
   ```

2. **Root cause**: Source data contains NULLs where NOT NULL constraint exists

3. **Prevention**: Add NOT NULL tests in dbt with tolerance for known edge cases
"""
    elif "column" in root_lower and "not exist" in root_lower:
        fix = """## Recommended Fix

1. **Immediate**: Check if column was renamed/dropped in upstream model
2. **If intentional**: Update all dependent models to match new schema
3. **If accidental**: Restore column from backup or re-add

4. **Prevention**: Implement schema change detection alerts
"""
    elif "duplicate" in root_lower or "unique" in root_lower:
        fix = """## Recommended Fix

1. **Immediate**: Add DISTINCT or GROUP BY to deduplicate source query
2. **Investigate**: Find why duplicates are entering the pipeline

3. **Prevention**: Add unique key constraints at source
"""
    else:
        fix = f"""## Recommended Fix

1. **Investigate**: Review logs for specific error details
2. **Identify**: Check which upstream dependencies changed recently
3. **Fix**: Address the root cause: {root_cause}

4. **Prevention**: Implement more comprehensive testing
"""

    return fix


def _fallback_replay_fix(state: ReplayState) -> str:
    change_type = state.get("change_type", "")
    downstream_count = state.get("downstream_count", 0)

    if change_type == "column_drop":
        return "HIGH RISK: Dropping columns breaks dependent models. Use soft-delete (add deleted_at flag) instead."
    elif change_type == "column_type_change":
        return f"Review {downstream_count} downstream models for type compatibility before proceeding."
    elif change_type == "model_removed":
        return "CRITICAL: Removing models breaks all downstream dependencies. Deprecate instead."
    else:
        return "Review impact assessment before proceeding with change."
