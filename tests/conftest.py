"""Shared fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from metadata_sniffer.config import Settings
from metadata_sniffer.web.app import create_app


@pytest.fixture
def demo_settings(tmp_path: Path) -> Settings:
    return Settings(
        demo=True,
        credentials_path=tmp_path / "credentials.json",
        token_path=tmp_path / "token.json",
        output_dir=tmp_path / "output",
        host="127.0.0.1",
        port=8000,
        operator="Demo Examiner",
        language="en",
    )


@pytest.fixture
def client(demo_settings: Settings) -> TestClient:
    return TestClient(create_app(demo_settings))
