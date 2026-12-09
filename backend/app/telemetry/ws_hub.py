"""WebSocket broadcaster for real-time telemetry and incident notifications."""

import asyncio
from typing import Any

from fastapi import WebSocket


class LiveEventHub:
    """Manages active WebSocket dashboard subscribers."""

    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            self._connections.discard(websocket)

    async def broadcast(self, event_kind: str, payload: dict[str, Any]) -> None:
        """Broadcast JSON update to connected clients, dropping closed connections safely."""
        async with self._lock:
            targets = list(self._connections)
        if not targets:
            return

        message = {"kind": event_kind, "payload": payload}
        stale: list[WebSocket] = []
        for ws in targets:
            try:
                await ws.send_json(message)
            except Exception:
                stale.append(ws)
        if stale:
            async with self._lock:
                for ws in stale:
                    self._connections.discard(ws)


live_hub = LiveEventHub()
