"""WebSocket live stream router."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.telemetry.ws_hub import live_hub

router = APIRouter(tags=["stream"])


@router.websocket("/ws/live")
async def websocket_live_stream(websocket: WebSocket) -> None:
    """Subscribe dashboard clients to real-time telemetry and incident updates."""
    await live_hub.connect(websocket)
    try:
        while True:
            # Keep connection alive; ignore client ping text safely
            await websocket.receive_text()
    except WebSocketDisconnect:
        await live_hub.disconnect(websocket)
    except Exception:
        await live_hub.disconnect(websocket)
