from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from apps.api.core.config import settings
from apps.api.core.logging import setup_logging
from apps.api.routes import diagnose, replay, incidents, health, assets, ingest

logger = logging.getLogger("pipelinemedic")


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("PipelineMedic starting up")
    yield
    logger.info("PipelineMedic shutting down")


app = FastAPI(
    title="PipelineMedic API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(assets.router, prefix="/api/v1")
app.include_router(incidents.router, prefix="/api/v1")
app.include_router(diagnose.router, prefix="/api/v1")
app.include_router(replay.router, prefix="/api/v1")
app.include_router(ingest.router, prefix="/api/v1")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return {"error": "Internal server error", "detail": str(exc)}
