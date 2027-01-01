import pytest

from metadata_sniffer.cli import main


def test_cli_rejects_bad_target() -> None:
    assert main(["extract", "--demo", "--target", "https://example.com/nope"]) == 2


def test_cli_version(capsys: pytest.CaptureFixture[str]) -> None:
    try:
        main(["--version"])
    except SystemExit as exc:
        assert exc.code == 0
    captured = capsys.readouterr()
    assert "metadata-sniffer" in captured.out
