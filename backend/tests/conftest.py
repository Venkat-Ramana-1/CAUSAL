"""Shared pytest fixtures configuring isolated temporary SQLite databases."""

import sys
from collections.abc import AsyncGenerator
from pathlib import Path

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

CAUSAL_ROOT = Path(__file__).resolve().parents[2]
if str(CAUSAL_ROOT) not in sys.path:
    sys.path.insert(0, str(CAUSAL_ROOT))

from app.core.database import create_engine_from_url, get_db, init_db
from app.main import create_app


@pytest.fixture
async def client_and_session(tmp_path: Path) -> AsyncGenerator[tuple[httpx.AsyncClient, async_sessionmaker[AsyncSession]], None]:
    """Provide an isolated FastAPI test client backed by a fresh temp SQLite WAL database."""
    db_file = tmp_path / "test_causal.db"
    test_engine = create_engine_from_url(f"sqlite+aiosqlite:///{db_file.as_posix()}")
    await init_db(test_engine)
    session_factory = async_sessionmaker(bind=test_engine, expire_on_commit=False, class_=AsyncSession)

    app = create_app()

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://causal.test") as client:
        yield client, session_factory

    await test_engine.dispose()
