"""Lightweight telemetry emitter forwarding real tracebacks and spans to CAUSAL."""

import traceback
from typing import Any
from uuid import uuid4

import httpx


class CausalTelemetryClient:
    """Emits sanitized execution spans and exception payloads to CAUSAL."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        service_name: str = "demo-orders-api",
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.service_name = service_name
        self.transport = transport

    async def send_event(self, payload: dict[str, Any]) -> dict[str, Any] | None:
        """Send a single telemetry event to CAUSAL ingestion API."""
        if not self.api_key:
            return None

        is_local = "127.0.0.1" in self.base_url or "localhost" in self.base_url
        async with httpx.AsyncClient(
            base_url=self.base_url,
            transport=self.transport,
            timeout=5.0,
            trust_env=not is_local,
        ) as client:
            resp = await client.post(
                "/api/v1/telemetry/events",
                json=payload,
                headers={"X-Causal-Key": self.api_key},
            )
            resp.raise_for_status()
            return resp.json()

    async def report_span(
        self,
        *,
        component_name: str,
        message: str,
        duration_ms: float,
        trace_id: str | None = None,
        attributes: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        """Emit a healthy request/operation span."""
        return await self.send_event(
            {
                "event_type": "span",
                "severity": "low",
                "service_name": self.service_name,
                "component_name": component_name,
                "trace_id": trace_id or str(uuid4()),
                "span_id": str(uuid4())[:16],
                "duration_ms": round(duration_ms, 2),
                "message": message,
                "attributes": attributes or {},
            }
        )

    async def report_exception(
        self,
        exc: BaseException,
        *,
        component_name: str,
        duration_ms: float | None = None,
        trace_id: str | None = None,
        attributes: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        """Extract real Python stack frames and emit an exception telemetry event."""
        tb = traceback.extract_tb(exc.__traceback__)
        frames = [
            {
                "filename": frame.filename,
                "function": frame.name,
                "lineno": frame.lineno,
                "code_line": frame.line,
            }
            for frame in tb
        ]
        return await self.send_event(
            {
                "event_type": "exception",
                "service_name": self.service_name,
                "component_name": component_name,
                "trace_id": trace_id or str(uuid4()),
                "span_id": str(uuid4())[:16],
                "duration_ms": round(duration_ms, 2) if duration_ms is not None else None,
                "message": f"{type(exc).__name__}: {exc}",
                "exception_type": type(exc).__name__,
                "stack_frames": frames,
                "attributes": attributes or {},
            }
        )
