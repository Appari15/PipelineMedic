from typing import Optional
from apps.api.services.openmetadata_client import OpenMetadataClient


class LineageService:
    def __init__(self):
        self.om = OpenMetadataClient()

    async def get_lineage(self, fqn: str, depth: int = 3) -> dict:
        try:
            lineage = await self.om.get_lineage("table", fqn, depth=depth)
            return self._parse_lineage(lineage)
        except Exception:
            return self._build_mock_lineage(fqn)

    def _parse_lineage(self, lineage: dict) -> dict:
        upstream = []
        downstream = []

        for edge in lineage.get("upstreamEntities", []):
            upstream.append({
                "fqn": edge.get("fullyQualifiedName", ""),
                "name": edge.get("name", ""),
                "type": edge.get("entityType", ""),
            })

        for edge in lineage.get("downstreamEntities", []):
            downstream.append({
                "fqn": edge.get("fullyQualifiedName", ""),
                "name": edge.get("name", ""),
                "type": edge.get("entityType", ""),
            })

        return {"upstream": upstream, "downstream": downstream}

    def _build_mock_lineage(self, fqn: str) -> dict:
        model_map = {
            "raw_orders": {
                "upstream": [],
                "downstream": ["analytics.stg_orders", "analytics.fct_orders"],
            },
            "raw_customers": {
                "upstream": [],
                "downstream": ["analytics.stg_customers", "analytics.dim_customers"],
            },
            "stg_orders": {
                "upstream": ["analytics.raw_orders"],
                "downstream": ["analytics.fct_orders"],
            },
            "stg_customers": {
                "upstream": ["analytics.raw_customers"],
                "downstream": ["analytics.dim_customers"],
            },
            "fct_orders": {
                "upstream": ["analytics.raw_orders", "analytics.stg_orders"],
                "downstream": ["analytics.rpt_customer_orders"],
            },
            "dim_customers": {
                "upstream": ["analytics.raw_customers", "analytics.stg_customers"],
                "downstream": ["analytics.rpt_customer_orders"],
            },
            "rpt_customer_orders": {
                "upstream": ["analytics.fct_orders", "analytics.dim_customers"],
                "downstream": [],
            },
        }

        parts = fqn.split(".")
        model_name = parts[-1] if parts else fqn

        for key, lineage in model_map.items():
            if key == model_name or key in fqn:
                return lineage

        return {"upstream": [], "downstream": []}

    async def get_asset_details(self, fqn: str) -> dict:
        try:
            return await self.om.get_table(fqn)
        except Exception:
            return self._mock_asset_details(fqn)

    def _mock_asset_details(self, fqn: str) -> dict:
        return {
            "id": "mock-id",
            "fullyQualifiedName": fqn,
            "name": fqn.split(".")[-1] if "." in fqn else fqn,
            "description": f"Mock asset for {fqn}",
            "columns": [],
            "owner": {"name": "data-team"},
            "tags": [],
        }
