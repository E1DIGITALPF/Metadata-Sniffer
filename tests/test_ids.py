from metadata_sniffer.ids import parse_drive_target


def test_raw_id() -> None:
    target = parse_drive_target("demoFolderNorthbridge0001")
    assert target is not None
    assert target.id == "demoFolderNorthbridge0001"
    assert target.kind == "unknown"


def test_folder_url() -> None:
    target = parse_drive_target(
        "https://drive.google.com/drive/folders/demoFolderNorthbridge0001?usp=sharing"
    )
    assert target is not None
    assert target.kind == "folder"
    assert target.id == "demoFolderNorthbridge0001"


def test_file_and_docs_urls() -> None:
    file_target = parse_drive_target("https://drive.google.com/file/d/demoFileComplaint0004/view")
    docs_target = parse_drive_target("https://docs.google.com/document/d/demoFileNotes0007/edit")
    open_target = parse_drive_target("https://drive.google.com/open?id=demoFilePayroll0005")
    assert file_target is not None and file_target.kind == "file"
    assert docs_target is not None and docs_target.id == "demoFileNotes0007"
    assert open_target is not None and open_target.id == "demoFilePayroll0005"


def test_rejects_unrelated_url() -> None:
    assert parse_drive_target("https://example.com/not-drive") is None
    assert parse_drive_target("") is None
    assert parse_drive_target("short") is None
