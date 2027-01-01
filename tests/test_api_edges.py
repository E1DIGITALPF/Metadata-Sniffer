from pathlib import Path

from fastapi.testclient import TestClient

from metadata_sniffer.config import Settings
from metadata_sniffer.web.app import create_app


def test_i18n_and_missing_exports(client: TestClient) -> None:
    spanish = client.get("/api/i18n/es")
    assert spanish.status_code == 200
    assert spanish.json()["start"] == "Iniciar extracción"
    missing = client.get("/api/i18n/de")
    assert missing.status_code == 404
    assert client.get("/api/result").status_code == 404
    assert client.get("/api/export/json").status_code == 404
    assert client.get("/api/export/docx").status_code == 404
    assert client.post("/api/stop").status_code == 200


def test_live_mode_requires_credentials(tmp_path: Path) -> None:
    root = tmp_path
    settings = Settings(
        demo=False,
        credentials_path=root / "credentials.json",
        token_path=root / "token.json",
        output_dir=root / "output",
        host="127.0.0.1",
        port=8000,
        operator="",
        language="en",
    )
    client = TestClient(create_app(settings))
    response = client.post("/api/extract", json={"target": "demoFolderNorthbridge0001"})
    assert response.status_code == 400


def test_accepts_valid_client_upload(client: TestClient, demo_settings: Settings) -> None:
    payload = (
        b'{"installed":{"client_id":"demo.apps.googleusercontent.com",'
        b'"client_secret":"fake-secret"}}'
    )
    response = client.post(
        "/api/credentials",
        files={"file": ("credentials.json", payload, "application/json")},
    )
    assert response.status_code == 200
    assert demo_settings.credentials_path.is_file()
    bootstrap = client.get("/api/bootstrap")
    assert bootstrap.status_code == 200
    assert bootstrap.json()["version"]


def test_rejects_invalid_client_upload(client: TestClient) -> None:
    response = client.post(
        "/api/credentials",
        files={"file": ("credentials.json", b'{"hello":"world"}', "application/json")},
    )
    assert response.status_code == 400
