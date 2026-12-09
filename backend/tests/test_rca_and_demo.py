"""End-to-end integration test running the failing Signature Demo app against CAUSAL."""

from pathlib import Path

import httpx
import pytest

from examples.demo_orders_app.main import create_demo_app
from examples.demo_orders_app.telemetry_reporter import CausalTelemetryClient


@pytest.mark.asyncio
async def test_signature_demo_db_failure_capture_and_rule_rca(client_and_session, tmp_path: Path) -> None:
    causal_client, _ = client_and_session
    demo_dir = Path(__file__).resolve().parents[2] / "examples" / "demo_orders_app"

    # 1. Register demo project with its real workspace path
    proj_resp = await causal_client.post(
        "/api/v1/projects",
        json={
            "name": "Demo Orders Service",
            "description": "End-to-end failing demo service",
            "workspace_path": str(demo_dir),
        },
    )
    assert proj_resp.status_code == 201
    project = proj_resp.json()

    # 2. Wire demo app telemetry directly to CAUSAL ASGI test client
    class _DirectClientTransport(httpx.AsyncBaseTransport):
        async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
            return await causal_client.request(
                method=request.method,
                url=str(request.url.raw_path.decode("ascii")),
                headers=dict(request.headers),
                content=request.content,
            )

    reporter = CausalTelemetryClient(
        base_url="http://causal.test",
        api_key=project["api_key"],
        transport=_DirectClientTransport(),
    )
    demo_app = create_demo_app(db_path=tmp_path / "healthy_orders.db", telemetry_client=reporter)
    demo_transport = httpx.ASGITransport(app=demo_app)

    async with httpx.AsyncClient(transport=demo_transport, base_url="http://demo.test") as demo_client:
        # Healthy request creates span without incident
        ok_resp = await demo_client.post(
            "/orders",
            json={"item": "laptop-stand", "quantity": 1, "total_cents": 3500},
        )
        assert ok_resp.status_code == 200

        # Switch demo DB into missing_table failure mode
        mode_resp = await demo_client.post("/chaos/db-mode", json={"mode": "missing_table"})
        assert mode_resp.status_code == 200

        # Trigger two real SQLite OperationalError failures
        fail_1 = await demo_client.post("/orders", json={"item": "monitor-arm", "quantity": 1, "total_cents": 8900})
        fail_2 = await demo_client.post("/orders", json={"item": "dock", "quantity": 2, "total_cents": 15900})
        assert fail_1.status_code == 500
        assert fail_2.status_code == 500

    # 3. Verify CAUSAL grouped both real DB failures into one database incident
    incidents = (await causal_client.get("/api/v1/incidents", params={"project_id": project["id"]})).json()
    assert len(incidents) == 1
    incident = incidents[0]
    assert incident["category"] == "database"
    assert incident["occurrence_count"] == 2
    assert "OperationalError" in incident["title"]

    # 4. Run rule-based Root Cause Analysis and verify empirical source lines + epistemic split
    rca_resp = await causal_client.post(f"/api/v1/incidents/{incident['id']}/analyze")
    assert rca_resp.status_code == 201
    report = rca_resp.json()

    assert report["provider_used"] == "rule_based"
    assert report["confidence_score"] >= 0.85
    assert "no such table" in report["probable_root_cause"].lower() or "schema" in report["probable_root_cause"].lower()
    assert len(report["confirmed_findings"]) >= 3
    assert len(report["ai_hypotheses"]) >= 1
    assert any(f["file_path"] == "db.py" and len(f["snippet"]) > 0 for f in report["affected_files"])

    # 5. Verify overview metrics match real event/incident counts (1 healthy span + 2 failing exceptions = 3 total)
    overview = (await causal_client.get("/api/v1/overview", params={"project_id": project["id"]})).json()
    assert overview["total_events"] == 3
    assert overview["error_events"] == 2
    assert overview["active_incidents"] == 1
    assert overview["request_success_rate"] == pytest.approx(33.33, rel=0.02)
    assert overview["avg_response_time_ms"] is not None
