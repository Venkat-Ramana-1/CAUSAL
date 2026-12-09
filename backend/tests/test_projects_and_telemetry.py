"""Integration tests for project lifecycle, telemetry ingestion, and incident grouping."""

from pathlib import Path

import pytest


@pytest.mark.asyncio
async def test_project_ingestion_redaction_and_incident_dedup(client_and_session, tmp_path: Path) -> None:
    client, _ = client_and_session
    workspace = tmp_path / "my_service"
    workspace.mkdir()

    # Create project
    create_resp = await client.post(
        "/api/v1/projects",
        json={
            "name": "Payment Gateway",
            "description": "Test service",
            "workspace_path": str(workspace),
        },
    )
    assert create_resp.status_code == 201
    project = create_resp.json()
    api_key = project["api_key"]
    assert api_key.startswith("causal_proj_")

    # Reject missing or wrong ingestion key
    bad_ingest = await client.post(
        "/api/v1/telemetry/events",
        json={"message": "boom"},
        headers={"X-Causal-Key": "causal_proj_invalid"},
    )
    assert bad_ingest.status_code == 401

    # Send identical exception twice with transient IDs and an embedded secret
    for order_num in ("101", "202"):
        resp = await client.post(
            "/api/v1/telemetry/events",
            headers={"X-Causal-Key": api_key},
            json={
                "event_type": "exception",
                "service_name": "payments",
                "component_name": "checkout_handler",
                "exception_type": "TimeoutError",
                "message": f"Gateway request {order_num} timed out with token=sk-secret9999888877776666",
                "stack_frames": [
                    {"filename": "checkout.py", "function": "charge_card", "lineno": 44}
                ],
                "attributes": {"http_status": 504, "authorization": "Bearer topsecret123"},
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["redactions_applied"] >= 2

    # Confirm deduplication grouped both events into one incident
    incidents = (await client.get("/api/v1/incidents", params={"project_id": project["id"]})).json()
    assert len(incidents) == 1
    assert incidents[0]["occurrence_count"] == 2
    assert incidents[0]["category"] == "network"
    assert incidents[0]["severity"] == "critical" or incidents[0]["severity"] == "high"

    # Confirm stored events have redacted secrets
    events = (await client.get("/api/v1/telemetry/events", params={"project_id": project["id"]})).json()
    assert len(events) == 2
    for ev in events:
        assert "sk-secret9999888877776666" not in ev["message"]
        assert "topsecret123" not in str(ev["attributes"])
        assert "[REDACTED]" in ev["message"]

    # Confirm user-controlled telemetry purge and project deletion
    purge_resp = await client.delete("/api/v1/telemetry/events", params={"project_id": project["id"]})
    assert purge_resp.status_code == 200
    assert purge_resp.json()["deleted"] == 2

    del_resp = await client.delete(f"/api/v1/projects/{project['id']}")
    assert del_resp.status_code == 204
