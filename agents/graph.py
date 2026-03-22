from langgraph.graph import StateGraph, END
from agents.state import DiagnosisState, ReplayState
from agents.nodes.fetch_context import fetch_context
from agents.nodes.diagnose_root_cause import diagnose_root_cause
from agents.nodes.estimate_blast_radius import estimate_blast_radius
from agents.nodes.propose_fix import propose_fix
from agents.nodes.draft_status_update import draft_status_update
from agents.nodes.human_review import human_review_gate
from agents.nodes.detect_change import detect_change_impact


def _should_review(state: DiagnosisState) -> str:
    if state.get("needs_human_review"):
        return "human_review"
    return "done"


def build_diagnosis_graph() -> StateGraph:
    g = StateGraph(DiagnosisState)

    g.add_node("fetch_context", fetch_context)
    g.add_node("diagnose_root_cause", diagnose_root_cause)
    g.add_node("estimate_blast", estimate_blast_radius)
    g.add_node("propose_fix", propose_fix)
    g.add_node("draft_update", draft_status_update)
    g.add_node("human_review", human_review_gate)

    g.set_entry_point("fetch_context")
    g.add_edge("fetch_context", "diagnose_root_cause")
    g.add_edge("diagnose_root_cause", "estimate_blast")
    g.add_edge("estimate_blast", "propose_fix")
    g.add_edge("propose_fix", "draft_update")

    g.add_conditional_edges("draft_update", _should_review, {
        "human_review": "human_review",
        "done": END,
    })
    g.add_edge("human_review", END)

    return g.compile()


def build_replay_graph() -> StateGraph:
    g = StateGraph(ReplayState)

    g.add_node("detect_change_impact", detect_change_impact)
    g.add_node("propose_fix", propose_fix)

    g.set_entry_point("detect_change_impact")
    g.add_edge("detect_change_impact", "propose_fix")
    g.add_edge("propose_fix", END)

    return g.compile()


_diagnosis_graph = build_diagnosis_graph()
_replay_graph = build_replay_graph()


async def run_diagnosis_graph(context: dict) -> dict:
    initial_state: DiagnosisState = {
        "asset_fqn": context.get("asset_fqn", ""),
        "raw_log": context.get("raw_log"),
        "question": context.get("question"),
        "incident": context.get("incident"),
        "lineage": context.get("lineage"),
        "recent_incidents": context.get("recent_incidents"),
        "schema_info": None,
        "messages": [],
        "root_cause": None,
        "blast_radius": None,
        "recommended_fix": None,
        "status_update_draft": None,
        "confidence": None,
        "sources": None,
        "needs_human_review": False,
        "approved": False,
    }
    result = await _diagnosis_graph.ainvoke(initial_state)
    return result


async def run_replay_graph(context: dict) -> dict:
    initial_state: ReplayState = {
        "asset_fqn": context["asset_fqn"],
        "change_type": context["change_type"],
        "change_detail": context["change_detail"],
        "downstream": context.get("downstream", []),
        "downstream_count": context.get("downstream_count", 0),
        "messages": [],
        "impacted_assets": None,
        "predicted_failures": None,
        "risk_assessment": None,
        "recommended_action": None,
    }
    result = await _replay_graph.ainvoke(initial_state)
    return result
