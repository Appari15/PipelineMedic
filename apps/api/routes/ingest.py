import json
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
import logging

logger = logging.getLogger("pipelinemedic")

router = APIRouter(tags=["ingest"])


class IngestDbtResponse(BaseModel):
    status: str
    tables_created: int
    lineage_edges: int
    errors: int = 0


class IngestLogsResponse(BaseModel):
    status: str
    logs_ingested: int


@router.post("/ingest/dbt", response_model=IngestDbtResponse)
async def ingest_dbt(manifest: UploadFile = File(...)):
    try:
        content = await manifest.read()
        manifest_data = json.loads(content)

        tables_created = 0
        lineage_edges = 0

        nodes = manifest_data.get("nodes", {})
        for node_name, node in nodes.items():
            if node.get("resource_type") == "model":
                tables_created += 1

            depends_on = node.get("depends_on", {}).get("nodes", [])
            lineage_edges += len(depends_on)

        logger.info(f"Parsed dbt manifest: {tables_created} tables, {lineage_edges} lineage edges")

        return IngestDbtResponse(
            status="success",
            tables_created=tables_created,
            lineage_edges=lineage_edges,
        )
    except json.JSONDecodeError:
        raise HTTPException(422, "Invalid JSON in manifest file")
    except Exception as e:
        logger.error(f"Error ingesting dbt manifest: {e}")
        raise HTTPException(500, f"Error processing manifest: {str(e)}")


@router.post("/ingest/logs", response_model=IngestLogsResponse)
async def ingest_logs(
    logs: list[UploadFile] = File(...),
):
    try:
        ingested = 0
        for log_file in logs:
            content = await log_file.read()
            if len(content) > 0:
                ingested += 1

        logger.info(f"Ingested {ingested} log files")

        return IngestLogsResponse(
            status="success",
            logs_ingested=ingested,
        )
    except Exception as e:
        logger.error(f"Error ingesting logs: {e}")
        raise HTTPException(500, f"Error processing logs: {str(e)}")
