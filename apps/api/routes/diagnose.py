import uuid
from fastapi import APIRouter, BackgroundTasks, HTTPException
from apps.api.schemas.diagnosis import (
    DiagnoseRequest, DiagnoseResponse, DiagnosisResult,
)
from apps.api.services.lineage_service import LineageService
from apps.api.services.incident_service import IncidentService
from agents.graph import run_diagnosis_graph

router = APIRouter(tags=["diagnosis"])

_results: dict[str, DiagnosisResult] = {}


async def _run(run_id: str, req: DiagnoseRequest):
    try:
        _results[run_id] = DiagnosisResult(run_id=run_id, status="running")

        lineage_svc = LineageService()
        incident_svc = IncidentService()

        context = {}
        if req.incident_id:
            incident = await incident_svc.get(req.incident_id)
            if not incident:
                _results[run_id] = DiagnosisResult(run_id=run_id, status="failed")
                return
            context["incident"] = incident
            context["asset_fqn"] = incident["affected_asset"]
        elif req.asset_fqn:
            context["asset_fqn"] = req.asset_fqn

        if context.get("asset_fqn"):
            context["lineage"] = await lineage_svc.get_lineage(context["asset_fqn"])
            context["recent_incidents"] = await incident_svc.recent_for_asset(
                context["asset_fqn"], limit=5
            )

        if req.raw_log:
            context["raw_log"] = req.raw_log
        if req.question:
            context["question"] = req.question

        result = await run_diagnosis_graph(context)

        _results[run_id] = DiagnosisResult(
            run_id=run_id,
            status="completed",
            root_cause=result.get("root_cause"),
            blast_radius=result.get("blast_radius"),
            recommended_fix=result.get("recommended_fix"),
            status_update_draft=result.get("status_update_draft"),
            confidence=result.get("confidence"),
            sources=result.get("sources"),
        )
    except Exception as exc:
        import traceback
        error_details = f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}"
        _results[run_id] = DiagnosisResult(
            run_id=run_id,
            status="failed",
            root_cause=error_details,
        )


@router.post("/diagnose", response_model=DiagnoseResponse)
async def diagnose(req: DiagnoseRequest, bg: BackgroundTasks):
    run_id = str(uuid.uuid4())
    _results[run_id] = DiagnosisResult(run_id=run_id, status="queued")
    bg.add_task(_run, run_id, req)
    return DiagnoseResponse(run_id=run_id, status="queued")


@router.get("/diagnose/{run_id}", response_model=DiagnosisResult)
async def get_diagnosis(run_id: str):
    if run_id not in _results:
        raise HTTPException(404, "Run not found")
    return _results[run_id]
