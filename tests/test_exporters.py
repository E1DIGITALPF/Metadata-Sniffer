from pathlib import Path

from metadata_sniffer.exporters import ExportBundle
from metadata_sniffer.extractor import MetadataExtractor
from metadata_sniffer.ids import parse_drive_target
from metadata_sniffer.mock_drive import DEMO_FOLDER_ID, MockDriveGateway


def test_exports_write_all_formats(tmp_path: Path) -> None:
    extractor = MetadataExtractor(MockDriveGateway())
    result = extractor.extract(parse_drive_target(DEMO_FOLDER_ID), demo=True)
    bundle = ExportBundle(tmp_path, "demo_report")
    artifacts = bundle.write_all(result)
    for fmt in ("json", "csv", "html", "pdf"):
        path = Path(artifacts[fmt]["path"])
        assert path.is_file()
        assert len(artifacts[fmt]["sha256"]) == 64
    html = Path(artifacts["html"]["path"]).read_text(encoding="utf-8")
    assert "Chain of custody" in html
    assert "DEMO DATA" in html
    assert "alex.rivera@example.com" in html
    json_text = Path(artifacts["json"]["path"]).read_text(encoding="utf-8")
    assert "forensic_integrity_hash_sha256" in json_text
    assert "UTC" in json_text
