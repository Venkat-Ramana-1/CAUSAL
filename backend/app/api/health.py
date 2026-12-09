"""Health and capability check endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.models import Incident, Project, TelemetryEvent
from app.core.schemas import HealthOut

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthOut)
async def get_health(db: AsyncSession = Depends(get_db)) -> HealthOut:
    """Verify database connectivity and report live entity counts."""
    settings = get_settings()
    await db.execute(text("SELECT 1"))

    projects_count = (await db.execute(select(func.count(Project.id)))).scalar_one()
    incidents_count = (await db.execute(select(func.count(Incident.id)))).scalar_one()
    events_count = (await db.execute(select(func.count(TelemetryEvent.id)))).scalar_one()

    return HealthOut(
        status="healthy",
        app_name=settings.app_name,
        version=settings.version,
        database_ok=True,
        ai_provider=settings.ai_provider,
        projects_count=projects_count,
        incidents_count=incidents_count,
        events_count=events_count,
    )
