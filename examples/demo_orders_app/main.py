"""Intentionally breakable Demo Orders FastAPI app for CAUSAL signature verification."""

import os
import time
from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from examples.demo_orders_app.db import OrderRepository
from examples.demo_orders_app.telemetry_reporter import CausalTelemetryClient


class OrderCreate(BaseModel):
    item: str = Field(..., min_length=1, max_length=120)
    quantity: int = Field(default=1, ge=1, le=100)
    total_cents: int = Field(default=1999, ge=1)


class ChaosModePayload(BaseModel):
    mode: Literal["healthy", "missing_table", "unreachable_db"]


def create_demo_app(
    *,
    db_path: Path | None = None,
    telemetry_client: CausalTelemetryClient | None = None,
) -> FastAPI:
    """Create a standalone Demo Orders Service wired to emit real CAUSAL telemetry."""
    resolved_db = db_path or Path(__file__).resolve().parent / "demo_orders.db"
    repo = OrderRepository(resolved_db)
    repo.initialize()

    reporter = telemetry_client or CausalTelemetryClient(
        base_url=os.getenv("CAUSAL_BASE_URL", "http://127.0.0.1:8765"),
        api_key=os.getenv("CAUSAL_DEMO_API_KEY", ""),
    )

    demo = FastAPI(title="CAUSAL Demo Orders Service", version="0.1.0")
    demo.state.repo = repo
    demo.state.reporter = reporter

    @demo.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "db_mode": repo.mode}

    @demo.post("/chaos/db-mode")
    async def set_db_mode(payload: ChaosModePayload) -> dict[str, str]:
        repo.mode = payload.mode
        return {"db_mode": repo.mode}

    @demo.get("/orders")
    async def list_orders() -> dict[str, object]:
        started = time.perf_counter()
        trace_id = str(uuid4())
        try:
            items = repo.list_orders()
            elapsed = (time.perf_counter() - started) * 1000.0
            await reporter.report_span(
                component_name="orders_repository",
                message="GET /orders succeeded",
                duration_ms=elapsed,
                trace_id=trace_id,
                attributes={"endpoint": "/orders", "method": "GET", "http_status": 200},
            )
            return {"orders": items}
        except Exception as exc:
            elapsed = (time.perf_counter() - started) * 1000.0
            await reporter.report_exception(
                exc,
                component_name="orders_repository",
                duration_ms=elapsed,
                trace_id=trace_id,
                attributes={
                    "endpoint": "/orders",
                    "method": "GET",
                    "http_status": 500,
                    "db_mode": repo.mode,
                    "db_path": str(repo._target_connection_path()),
                    "db_query": "SELECT id, item, quantity, total_cents FROM orders",
                },
            )
            raise HTTPException(status_code=500, detail=f"Order listing failed: {exc}") from exc

    @demo.post("/orders")
    async def create_order(payload: OrderCreate) -> dict[str, object]:
        started = time.perf_counter()
        trace_id = str(uuid4())
        try:
            created = repo.create_order(payload.item, payload.quantity, payload.total_cents)
            elapsed = (time.perf_counter() - started) * 1000.0
            await reporter.report_span(
                component_name="orders_repository",
                message=f"POST /orders created order #{created['id']}",
                duration_ms=elapsed,
                trace_id=trace_id,
                attributes={"endpoint": "/orders", "method": "POST", "http_status": 201},
            )
            return {"order": created}
        except Exception as exc:
            elapsed = (time.perf_counter() - started) * 1000.0
            await reporter.report_exception(
                exc,
                component_name="orders_repository",
                duration_ms=elapsed,
                trace_id=trace_id,
                attributes={
                    "endpoint": "/orders",
                    "method": "POST",
                    "http_status": 500,
                    "db_mode": repo.mode,
                    "db_path": str(repo._target_connection_path()),
                    "db_query": "INSERT INTO orders (item, quantity, total_cents) VALUES (?, ?, ?)",
                },
            )
            raise HTTPException(status_code=500, detail=f"Order creation failed: {exc}") from exc

    return demo


app = create_demo_app()
