from typing import Optional, List
import json
from pathlib import Path


class IncidentService:
    def __init__(self):
        self._incidents_cache = self._load_incidents()

    def _load_incidents(self) -> List[dict]:
        incidents_dir = Path("/app/data/incidents")
        incidents = []

        if incidents_dir.exists():
            for inc_file in sorted(incidents_dir.glob("*.json"))[:20]:
                with open(inc_file, "r") as f:
                    data = json.load(f)
                    data["id"] = data.get("id", inc_file.stem)
                    data["status"] = data.get("status", "open")
                    incidents.append(data)

        return incidents

    async def list(
        self,
        severity: Optional[str] = None,
        asset: Optional[str] = None,
        limit: int = 20,
        offset: int = 0,
    ) -> List[dict]:
        results = self._incidents_cache

        if severity:
            results = [r for r in results if r.get("severity") == severity]
        if asset:
            results = [r for r in results if asset in r.get("affected_asset", "")]

        return results[offset:offset + limit]

    async def get(self, incident_id: str) -> Optional[dict]:
        for inc in self._incidents_cache:
            if inc.get("id") == incident_id:
                return inc
        return None

    async def get_detail(self, incident_id: str) -> Optional[dict]:
        inc = await self.get(incident_id)
        if not inc:
            return None

        return {
            **inc,
            "timeline": [
                {"event": "created", "timestamp": inc.get("created_at")},
                {"event": "status_change", "timestamp": inc.get("created_at")},
            ],
            "diagnosis": None,
        }

    async def create(self, body) -> dict:
        incident = {
            "id": f"inc_{len(self._incidents_cache) + 1:03d}",
            "title": body.title,
            "description": body.description,
            "severity": body.severity,
            "affected_asset": body.affected_asset,
            "source": body.source,
            "raw_log": body.raw_log,
            "status": "open",
        }
        self._incidents_cache.append(incident)
        return incident

    async def recent_for_asset(self, asset_fqn: str, limit: int = 5) -> List[dict]:
        matches = [i for i in self._incidents_cache if asset_fqn in i.get("affected_asset", "")]
        return matches[:limit]
