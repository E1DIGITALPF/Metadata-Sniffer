from pathlib import Path

from metadata_sniffer.cli import main


def test_cli_demo_extract(tmp_path: Path, monkeypatch: object) -> None:
    monkeypatch.setenv("METADATA_SNIFFER_OUTPUT_DIR", str(tmp_path))  # type: ignore[attr-defined]
    monkeypatch.setenv("METADATA_SNIFFER_DEMO", "1")  # type: ignore[attr-defined]
    code = main(["extract", "--demo", "--output", "cli_demo"])
    assert code == 0
    assert (tmp_path / "cli_demo.json").is_file()
    assert (tmp_path / "cli_demo.pdf").is_file()
