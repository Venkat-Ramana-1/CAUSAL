"""CAUSAL FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import health, incidents, overview, projects, telemetry, ws
from app.core.config import get_settings
from app.core.database import init_db


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize SQLite WAL schema on startup."""
    await init_db()
    yield


def create_app() -> FastAPI:
    """Create and configure the CAUSAL FastAPI application."""
    settings = get_settings()
    application = FastAPI(
        title="CAUSAL — Software Failure Intelligence Engine",
        description="Local-first debugging, telemetry analysis, and evidence-backed root cause engine.",
        version=settings.version,
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    prefix = "/api/v1"
    application.include_router(health.router, prefix=prefix)
    application.include_router(projects.router, prefix=prefix)
    application.include_router(telemetry.router, prefix=prefix)
    application.include_router(incidents.router, prefix=prefix)
    application.include_router(overview.router, prefix=prefix)
    application.include_router(ws.router)

    return application


app = create_app()
