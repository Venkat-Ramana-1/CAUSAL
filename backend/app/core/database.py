"""Async SQLAlchemy engine setup with SQLite WAL optimization."""

from collections.abc import AsyncGenerator

from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Base ORM class for all CAUSAL database models."""


def _configure_sqlite_pragmas(dbapi_connection, _connection_record) -> None:
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL;")
    cursor.execute("PRAGMA synchronous=NORMAL;")
    cursor.execute("PRAGMA foreign_keys=ON;")
    cursor.close()


def create_engine_from_url(db_url: str) -> AsyncEngine:
    """Create an async SQLAlchemy engine with SQLite WAL pragmas when applicable."""
    engine = create_async_engine(db_url, echo=False, future=True)
    if db_url.startswith("sqlite"):
        event.listen(engine.sync_engine, "connect", _configure_sqlite_pragmas)
    return engine


_settings = get_settings()
engine = create_engine_from_url(_settings.db_url)
AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)


async def init_db(target_engine: AsyncEngine | None = None) -> None:
    """Create database tables if they do not yet exist."""
    from app.core import models  # noqa: F401  Ensure metadata is populated

    eng = target_engine or engine
    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency yielding an async database session."""
    async with AsyncSessionLocal() as session:
        yield session
