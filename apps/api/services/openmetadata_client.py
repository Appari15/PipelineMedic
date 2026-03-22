import httpx
from apps.api.core.config import settings


class OpenMetadataClient:
    def __init__(self):
        self.base = settings.OPENMETADATA_URL
        self.headers = {}
        if settings.OPENMETADATA_TOKEN:
            self.headers["Authorization"] = f"Bearer {settings.OPENMETADATA_TOKEN}"

    async def list_tables(self, service: str = None, limit: int = 50) -> list[dict]:
        params = {"limit": limit, "fields": "owner,tags,columns"}
        if service:
            params["database"] = service
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.get(
                f"{self.base}/v1/tables", params=params, headers=self.headers
            )
            r.raise_for_status()
            return r.json().get("data", [])

    async def get_table(self, fqn: str) -> dict:
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.get(
                f"{self.base}/v1/tables/name/{fqn}",
                params={"fields": "owner,tags,columns,dataModel,joins"},
                headers=self.headers,
            )
            r.raise_for_status()
            return r.json()

    async def get_lineage(self, entity_type: str, fqn: str, depth: int = 3) -> dict:
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.get(
                f"{self.base}/v1/lineage/{entity_type}/name/{fqn}",
                params={"upstreamDepth": depth, "downstreamDepth": depth},
                headers=self.headers,
            )
            r.raise_for_status()
            return r.json()

    async def create_table(self, payload: dict) -> dict:
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.post(
                f"{self.base}/v1/tables", json=payload, headers=self.headers
            )
            r.raise_for_status()
            return r.json()

    async def add_lineage(self, payload: dict) -> dict:
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.post(
                f"{self.base}/v1/lineage", json=payload, headers=self.headers
            )
            r.raise_for_status()
            return r.json()

    async def create_service(self, service_type: str, payload: dict) -> dict:
        endpoint = f"{self.base}/v1/services/{service_type}Services"
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.post(endpoint, json=payload, headers=self.headers)
            if r.status_code == 409:
                return {"status": "already_exists"}
            r.raise_for_status()
            return r.json()
