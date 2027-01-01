from metadata_sniffer.hashing import forensic_integrity_hash


def _file(**overrides: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": "a",
        "name": "Report.pdf",
        "mime_type": "application/pdf",
        "created_time": "2024-01-01T00:00:00.000Z",
        "modified_time": "2024-01-02T00:00:00.000Z",
        "size_bytes": "10",
        "md5_checksum": "abc",
        "sha1_checksum": "",
        "sha256_checksum": "",
        "description": "",
        "trashed": False,
        "viewed_by_me_time": "2024-01-03T00:00:00.000Z",
    }
    base.update(overrides)
    return base


def test_hash_is_stable_across_view_time() -> None:
    first = forensic_integrity_hash([_file()])
    second = forensic_integrity_hash([_file(viewed_by_me_time="2025-06-01T00:00:00.000Z")])
    assert first == second
    assert len(first) == 64


def test_hash_changes_when_name_changes() -> None:
    first = forensic_integrity_hash([_file()])
    second = forensic_integrity_hash([_file(name="Renamed.pdf")])
    assert first != second


def test_hash_is_order_independent() -> None:
    a = _file(id="a")
    b = _file(id="b", name="Other.pdf")
    assert forensic_integrity_hash([a, b]) == forensic_integrity_hash([b, a])
