from pathlib import Path

import pytest

from metadata_sniffer.config import load_settings
from metadata_sniffer.formatting import file_type_label, format_size
from metadata_sniffer.jobs import JobStore
from metadata_sniffer.logging_setup import configure_logging
from metadata_sniffer.timeutil import format_drive_timestamp, parse_drive_timestamp, utc_now_iso


def test_utc_helpers() -> None:
    assert utc_now_iso().endswith("Z")
    assert format_drive_timestamp("2024-01-02T03:04:05.000Z") == "2024-01-02 03:04:05 UTC"
    assert format_drive_timestamp(None) is None
    assert format_drive_timestamp("not-a-date") == "not-a-date"
    parsed = parse_drive_timestamp("2024-01-02T03:04:05.000Z")
    assert parsed is not None
    assert parsed.tzinfo is not None
    assert parse_drive_timestamp("bad") is None
    assert parse_drive_timestamp(None) is None


def test_formatting() -> None:
    assert file_type_label("application/pdf") == "PDF"
    assert file_type_label("application/zip") == "ZIP"
    assert file_type_label("") == "Unknown"
    assert format_size(None) == "N/A"
    assert format_size(0) == "0 B"
    assert format_size("2048") == "2.00 KB"
    assert format_size("nope") == "nope"


def test_settings_from_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("METADATA_SNIFFER_DEMO", "yes")
    monkeypatch.setenv("METADATA_SNIFFER_LANG", "fr")
    monkeypatch.setenv("METADATA_SNIFFER_PORT", "not-a-port")
    monkeypatch.setenv("METADATA_SNIFFER_OUTPUT_DIR", str(tmp_path))
    settings = load_settings()
    assert settings.demo is True
    assert settings.language == "en"
    assert settings.port == 8000
    assert settings.output_dir == tmp_path


def test_job_store_lifecycle() -> None:
    store = JobStore()
    store.begin("demo")
    store.update("processing", 1, 2, "halfway")
    snapshot = store.snapshot()
    assert snapshot["status"] == "running"
    assert snapshot["progress"] == 1
    store.request_stop()
    assert store.should_stop() is True
    store.fail("stopped")
    assert store.snapshot()["status"] == "error"
    with pytest.raises(RuntimeError):
        running = JobStore()
        running.begin("one")
        running.begin("two")


def test_configure_logging() -> None:
    configure_logging()
