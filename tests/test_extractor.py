from metadata_sniffer.extractor import MetadataExtractor
from metadata_sniffer.ids import parse_drive_target
from metadata_sniffer.mock_drive import DEMO_FOLDER_ID, MockDriveGateway


def test_folder_extraction_includes_nested_files_and_paths() -> None:
    extractor = MetadataExtractor(MockDriveGateway())
    target = parse_drive_target(DEMO_FOLDER_ID)
    result = extractor.extract(target, include_trashed=False, include_revisions=True, demo=True)
    names = {item.name for item in result.files}
    assert "Complaint_Draft_v3.docx" in names
    assert "01 Evidence" in names
    assert "Old_Offer_Letter_DRAFT.docx" not in names
    complaint = next(item for item in result.files if item.name == "Complaint_Draft_v3.docx")
    assert "01 Evidence" in complaint.full_path
    assert complaint.created_time_utc is not None
    assert complaint.created_time_utc.endswith("UTC")
    assert complaint.md5_checksum
    assert complaint.permissions
    assert len(complaint.revisions) == 3
    assert result.custody.timezone == "UTC"
    assert result.custody.access_mode == "read-only"
    assert result.custody.forensic_integrity_hash_sha256
    assert result.demo is True


def test_trashed_files_optional() -> None:
    extractor = MetadataExtractor(MockDriveGateway())
    target = parse_drive_target(DEMO_FOLDER_ID)
    result = extractor.extract(target, include_trashed=True, include_revisions=False, demo=True)
    names = {item.name for item in result.files}
    assert "Old_Offer_Letter_DRAFT.docx" in names
    complaint = next(item for item in result.files if item.name == "Complaint_Draft_v3.docx")
    assert complaint.revisions == []


def test_single_file_target() -> None:
    extractor = MetadataExtractor(MockDriveGateway())
    target = parse_drive_target("https://drive.google.com/file/d/demoFileTermSheet0006/view")
    result = extractor.extract(target, demo=True)
    assert len(result.files) == 1
    assert result.files[0].name == "Settlement_Term_Sheet.pdf"
    assert result.files[0].sha256_checksum
