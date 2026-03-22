import uuid
from fastapi import APIRouter, BackgroundTasks, HTTPException
from apps.api.schemas.diagnosis import (
    ReplayRequest, ReplayResponse, ReplayResult,
)
from apps.api.services.lineage_service import LineageService
from apps.api.services.risk_service import RiskService
from agents.graph import run_replay_graph

router = APIRouter(tags=["replay"])

_results: dict[str, ReplayResult] = {}


async def _run(run_id: str, req: ReplayRequest):
    try:
        _results[run_id] = ReplayResult(
            run_id=run_id, status="running",
            impacted_assets=[], predicted_failures=[],
            risk_score=0.0, recommended_action="",
        )

        lineage_svc = LineageService()
        risk_svc = RiskService()

        lineage = await lineage_svc.get_lineage(req.asset_fqn)
        downstream = lineage.get("downstream", [])

        context = {
            "asset_fqn": req.asset_fqn,
            "change_type": req.change_type,
            "change_detail": req.change_detail,
            "downstream": downstream,
            "downstream_count": len(downstream),
        }

        result = await run_replay_graph(context)

        risk_score = await risk_svc.score(
            change_type=req.change_type,
            downstream_count=len(downstream),
            agent_assessment=result.get("risk_assessment", ""),
        )

        _results[run_id] = ReplayResult(
            run_id=run_id,
            status="completed",
            impacted_assets=result.get("impacted_assets") or [],
            predicted_failures=result.get("predicted_failures") or [],
            risk_score=risk_score,
            recommended_action=result.get("recommended_action") or "",
        )
    except Exception as exc:
        _results[run_id] = ReplayResult(
            run_id=run_id, status="failed",
            impacted_assets=[], predicted_failures=[],
            risk_score=0.0, recommended_action=str(exc),
        )


@router.post("/replay", response_model=ReplayResponse)
async def replay(req: ReplayRequest, bg: BackgroundTasks):
    run_id = str(uuid.uuid4())
    _results[run_id] = ReplayResult(
        run_id=run_id, status="queued",
        impacted_assets=[], predicted_failures=[],
        risk_score=0.0, recommended_action="",
    )
    bg.add_task(_run, run_id, req)
    return ReplayResponse(run_id=run_id, status="queued")


@router.get("/replay/{run_id}", response_model=ReplayResult)
async def get_replay(run_id: str):
    if run_id not in _results:
        raise HTTPException(404, "Run not found")
    return _results[run_id]
