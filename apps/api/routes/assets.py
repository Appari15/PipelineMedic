from fastapi import APIRouter, Query
from apps.api.services.lineage_service import LineageService
from apps.api.services.openmetadata_client import OpenMetadataClient

router = APIRouter(tags=["assets"])
om = OpenMetadataClient()
lineage_svc = LineageService()


MOCK_TABLES = [
    {"fullyQualifiedName": "analytics.raw_orders", "name": "raw_orders", "service": "analytics", "description": "Raw orders from e-commerce"},
    {"fullyQualifiedName": "analytics.raw_customers", "name": "raw_customers", "service": "analytics", "description": "Raw customer data"},
    {"fullyQualifiedName": "analytics.stg_orders", "name": "stg_orders", "service": "analytics", "description": "Staged orders"},
    {"fullyQualifiedName": "analytics.stg_customers", "name": "stg_customers", "service": "analytics", "description": "Staged customers"},
    {"fullyQualifiedName": "analytics.fct_orders", "name": "fct_orders", "service": "analytics", "description": "Fact orders"},
    {"fullyQualifiedName": "analytics.dim_customers", "name": "dim_customers", "service": "analytics", "description": "Customer dimension"},
    {"fullyQualifiedName": "analytics.rpt_customer_orders", "name": "rpt_customer_orders", "service": "analytics", "description": "Customer report"},
]


@router.get("/assets")
async def list_assets(service: str = None, limit: int = Query(50, le=100)):
    if service:
        return [t for t in MOCK_TABLES if t.get("service") == service][:limit]
    return MOCK_TABLES[:limit]


@router.get("/assets/{fqn:path}")
async def get_asset(fqn: str):
    for table in MOCK_TABLES:
        if table["fullyQualifiedName"] == fqn:
            return table
    return {"fullyQualifiedName": fqn, "name": fqn.split(".")[-1], "description": "Asset not found in catalog"}


@router.get("/assets/{fqn:path}/lineage")
async def get_lineage(fqn: str, depth: int = Query(3, le=10)):
    return await lineage_svc.get_lineage(fqn, depth=depth)
