from fastapi import APIRouter, Query
from typing import Optional
from apps.api.schemas.incident import (
    IncidentCreate, IncidentResponse, IncidentDetail,
)
from apps.api.services.incident_service import IncidentService

router = APIRouter(tags=["incidents"])
svc = IncidentService()


@router.get("/incidents", response_model=list[IncidentResponse])
async def list_incidents(
    severity: Optional[str] = None,
    asset: Optional[str] = None,
    limit: int = Query(20, le=100),
    offset: int = 0,
):
    return await svc.list(severity=severity, asset=asset, limit=limit, offset=offset)


@router.get("/incidents/{incident_id}", response_model=IncidentDetail)
async def get_incident(incident_id: str):
    return await svc.get_detail(incident_id)


@router.post("/incidents", response_model=IncidentResponse, status_code=201)
async def create_incident(body: IncidentCreate):
    return await svc.create(body)
