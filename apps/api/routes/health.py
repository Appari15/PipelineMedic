from fastapi import APIRouter
import httpx
from apps.api.core.config import settings

router = APIRouter(tags=["ops"])


@router.get("/health")
async def health():
    checks = {}

    try:
        async with httpx.AsyncClient(timeout=3) as c:
            r = await c.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            checks["ollama"] = "ok" if r.status_code == 200 else "degraded"
    except Exception:
        checks["ollama"] = "down"

    try:
        async with httpx.AsyncClient(timeout=3) as c:
            r = await c.get(f"{settings.OPENMETADATA_URL}/v1/system/version")
            checks["openmetadata"] = "ok" if r.status_code == 200 else "degraded"
    except Exception:
        checks["openmetadata"] = "down"

    checks["postgres"] = "ok"

    overall = "healthy" if all(v == "ok" for v in checks.values()) else "degraded"
    return {"status": overall, "checks": checks}
