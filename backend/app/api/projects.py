"""Project registration, key rotation, and user-controlled deletion endpoints."""

import re

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import record_audit
from app.core.database import get_db
from app.core.models import Project
from app.core.schemas import ProjectCreate, ProjectCreatedOut, ProjectOut
from app.security.keys import generate_project_api_key
from app.security.path_jail import validate_workspace_path

router = APIRouter(prefix="/projects", tags=["projects"])


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "project"


@router.get("", response_model=list[ProjectOut])
async def list_projects(db: AsyncSession = Depends(get_db)) -> list[Project]:
    """List all monitored projects ordered by creation time."""
    result = await db.execute(select(Project).order_by(Project.created_at.desc()))
    return list(result.scalars().all())


@router.post("", response_model=ProjectCreatedOut, status_code=status.HTTP_201_CREATED)
async def create_project(payload: ProjectCreate, db: AsyncSession = Depends(get_db)) -> ProjectCreatedOut:
    """Register a monitored project and issue a one-time scoped ingestion key."""
    validated_path: str | None = None
    if payload.workspace_path:
        try:
            validated_path = str(validate_workspace_path(payload.workspace_path))
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    base_slug = _slugify(payload.name)
    slug = base_slug
    suffix = 2
    while (await db.execute(select(Project.id).where(Project.slug == slug))).scalar_one_or_none():
        slug = f"{base_slug}-{suffix}"
        suffix += 1

    plaintext_key, prefix, key_hash = generate_project_api_key()
    project = Project(
        name=payload.name.strip(),
        slug=slug,
        description=payload.description.strip(),
        workspace_path=validated_path,
        api_key_hash=key_hash,
        api_key_prefix=prefix,
        retention_days=payload.retention_days,
    )
    db.add(project)
    await db.flush()
    await record_audit(
        db,
        action="project_create",
        target=f"project:{project.id}",
        details={"name": project.name, "slug": project.slug, "has_workspace": bool(validated_path)},
    )
    await db.commit()
    await db.refresh(project)

    return ProjectCreatedOut(
        id=project.id,
        name=project.name,
        slug=project.slug,
        description=project.description,
        workspace_path=project.workspace_path,
        api_key_prefix=project.api_key_prefix,
        retention_days=project.retention_days,
        created_at=project.created_at,
        updated_at=project.updated_at,
        api_key=plaintext_key,
    )


@router.get("/{project_id}", response_model=ProjectOut)
async def get_project(project_id: str, db: AsyncSession = Depends(get_db)) -> Project:
    """Retrieve a single project by ID."""
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


@router.post("/{project_id}/rotate-key", response_model=ProjectCreatedOut)
async def rotate_project_key(project_id: str, db: AsyncSession = Depends(get_db)) -> ProjectCreatedOut:
    """Rotate ingestion API key for a project and log the change."""
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    plaintext_key, prefix, key_hash = generate_project_api_key()
    project.api_key_prefix = prefix
    project.api_key_hash = key_hash
    await record_audit(db, action="project_rotate_key", target=f"project:{project.id}")
    await db.commit()
    await db.refresh(project)

    return ProjectCreatedOut(
        id=project.id,
        name=project.name,
        slug=project.slug,
        description=project.description,
        workspace_path=project.workspace_path,
        api_key_prefix=project.api_key_prefix,
        retention_days=project.retention_days,
        created_at=project.created_at,
        updated_at=project.updated_at,
        api_key=plaintext_key,
    )


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: str, db: AsyncSession = Depends(get_db)) -> None:
    """User-controlled deletion of a project and all its associated telemetry/incidents."""
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    await record_audit(
        db,
        action="project_delete",
        target=f"project:{project.id}",
        details={"name": project.name},
    )
    await db.delete(project)
    await db.commit()
