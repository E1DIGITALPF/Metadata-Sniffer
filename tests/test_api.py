import time

from fastapi.testclient import TestClient


def test_health_and_home(client: TestClient) -> None:
    health = client.get("/healthz")
    assert health.status_code == 200
    home = client.get("/")
    assert home.status_code == 200
    assert "Metadata Sniffer" in home.text
    assert "Demo mode is on" in home.text


def test_demo_extraction_flow(client: TestClient) -> None:
    started = client.post(
        "/api/extract",
        json={
            "target": "demoFolderNorthbridge0001",
            "output_name": "demo_case",
            "include_trashed": False,
            "include_revisions": True,
            "demo": True,
        },
    )
    assert started.status_code == 200
    status = "running"
    for _ in range(50):
        snapshot = client.get("/api/status").json()
        status = snapshot["status"]
        if status in {"completed", "error"}:
            break
        time.sleep(0.05)
    assert status == "completed", snapshot
    result = client.get("/api/result")
    assert result.status_code == 200
    payload = result.json()
    assert payload["demo"] is True
    assert payload["custody"]["examiner"] == "Demo Examiner"
    assert any(item["name"] == "Payroll_Summary_2024.xlsx" for item in payload["files"])
    detail = client.get("/api/files/demoFileComplaint0004")
    assert detail.status_code == 200
    assert len(detail.json()["revisions"]) == 3
    export = client.get("/api/export/json")
    assert export.status_code == 200
    html = client.get("/api/export/html")
    assert html.status_code == 200


def test_rejects_bad_target(client: TestClient) -> None:
    response = client.post(
        "/api/extract",
        json={"target": "https://example.com/nope", "demo": True},
    )
    assert response.status_code == 400
