"""Executable script demonstrating real failure capture -> incident grouping -> rule-based RCA."""

import asyncio
import json
import sys
from pathlib import Path

import httpx

CAUSAL_ROOT = Path(__file__).resolve().parents[2]
if str(CAUSAL_ROOT) not in sys.path:
    sys.path.insert(0, str(CAUSAL_ROOT))

from examples.demo_orders_app.main import create_demo_app
from examples.demo_orders_app.telemetry_reporter import CausalTelemetryClient


async def run_live_demo(causal_url: str = "http://127.0.0.1:8765") -> None:
    """Run against a live CAUSAL server to populate genuine project telemetry and RCA."""
    demo_dir = Path(__file__).resolve().parent
    is_local = "127.0.0.1" in causal_url or "localhost" in causal_url
    async with httpx.AsyncClient(base_url=causal_url, timeout=10.0, trust_env=not is_local) as client:
        project_resp = await client.post(
            "/api/v1/projects",
            json={
                "name": "Demo Orders Service",
                "description": "Signature failing FastAPI + SQLite application",
                "workspace_path": str(demo_dir),
            },
        )
        project_resp.raise_for_status()
        project = project_resp.json()
        api_key = project["api_key"]

    reporter = CausalTelemetryClient(base_url=causal_url, api_key=api_key)
    demo_app = create_demo_app(telemetry_client=reporter)
    transport = httpx.ASGITransport(app=demo_app)

    async with httpx.AsyncClient(transport=transport, base_url="http://demo.local", trust_env=False) as demo_client:
        # Healthy traffic
        await demo_client.post("/chaos/db-mode", json={"mode": "healthy"})
        await demo_client.post("/orders", json={"item": "mechanical-keyboard", "quantity": 1, "total_cents": 12900})
        await demo_client.get("/orders")

        # Controlled database failure
        await demo_client.post("/chaos/db-mode", json={"mode": "missing_table"})
        await demo_client.post("/orders", json={"item": "usb-c-hub", "quantity": 2, "total_cents": 4900})
        await demo_client.post("/orders", json={"item": "usb-c-hub", "quantity": 1, "total_cents": 2450})

    async with httpx.AsyncClient(base_url=causal_url, timeout=10.0, trust_env=not is_local) as client:
        incidents = (await client.get("/api/v1/incidents", params={"project_id": project["id"]})).json()
        latest_incident = incidents[0]
        report = (await client.post(f"/api/v1/incidents/{latest_incident['id']}/analyze")).json()
        print("Created Project:", project["id"])
        print("Grouped Incident:", latest_incident["id"], "Occurrences:", latest_incident["occurrence_count"])
        print("RCA Report:", json.dumps(report, indent=2))


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765"
    asyncio.run(run_live_demo(target))
