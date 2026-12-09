"""API edge cases, health check, key rotation, status transitions, and WebSocket stream tests."""

import pytest
from starlette.testclient import TestClient

from app.main import create_app


@pytest.mark.asyncio
async def test_health_key_rotation_and_incident_status_flow(client_and_session) -> None:
    client, _ = client_and_session

    health = await client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json()["database_ok"] is True
    assert health.json()["ai_provider"] == "rule_based"

    bad_proj = await client.post(
        "/api/v1/projects",
        json={"name": "Bad Path", "workspace_path": "C:/Windows"},
    )
    assert bad_proj.status_code == 400

    proj_resp = await client.post("/api/v1/projects", json={"name": "API Edge App"})
    assert proj_resp.status_code == 201
    proj = proj_resp.json()
    old_key = proj["api_key"]

    rot_resp = await client.post(f"/api/v1/projects/{proj['id']}/rotate-key")
    assert rot_resp.status_code == 200
    new_key = rot_resp.json()["api_key"]
    assert new_key != old_key

    # Old key must fail after rotation
    rejected = await client.post(
        "/api/v1/telemetry/events",
        headers={"X-Causal-Key": old_key},
        json={"message": "should fail"},
    )
    assert rejected.status_code == 401

    # Batch ingestion with new key
    batch = await client.post(
        "/api/v1/telemetry/events",
        headers={"X-Causal-Key": new_key},
        json={
            "events": [
                {
                    "event_type": "span",
                    "severity": "low",
                    "component_name": "health_route",
                    "duration_ms": 12.5,
                    "message": "GET /health ok",
                },
                {
                    "event_type": "exception",
                    "component_name": "config_loader",
                    "exception_type": "KeyError",
                    "message": "KeyError: 'PAYMENT_URL'",
                },
            ]
        },
    )
    assert batch.status_code == 201
    incident_id = batch.json()["incident_ids"][0]

    # Detail + status transition
    detail = await client.get(f"/api/v1/incidents/{incident_id}")
    assert detail.status_code == 200
    assert len(detail.json()["events"]) == 1

    patched = await client.patch(f"/api/v1/incidents/{incident_id}", json={"status": "resolved"})
    assert patched.status_code == 200
    assert patched.json()["status"] == "resolved"

    missing = await client.get("/api/v1/incidents/nonexistent-id")
    assert missing.status_code == 404


def test_websocket_live_stream_connection() -> None:
    app = create_app()
    with TestClient(app) as sync_client:
        with sync_client.websocket_connect("/ws/live") as ws:
            ws.send_text("ping")
