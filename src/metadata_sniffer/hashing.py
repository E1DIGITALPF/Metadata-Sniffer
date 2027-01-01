"""Deterministic forensic hashing of extracted metadata."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

FORENSIC_FIELDS: tuple[str, ...] = (
    "created_time",
    "description",
    "id",
    "md5_checksum",
    "mime_type",
    "modified_time",
    "name",
    "sha1_checksum",
    "sha256_checksum",
    "size_bytes",
    "trashed",
)


def sha256_bytes(payload: bytes) -> str:
    """Return the hex SHA-256 digest of ``payload``."""
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    """Return the hex SHA-256 digest of a file on disk."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _normalize(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return str(int(value)) if value.is_integer() else str(value)
    if isinstance(value, list):
        return ";".join(sorted(str(item).strip() for item in value if item))
    text = str(value).strip()
    return text


def canonical_forensic_payload(files: list[dict[str, Any]]) -> dict[str, Any]:
    """Build a sorted, field-normalized structure used as hash input.

    Viewing a file, changing a share link, or reordering permissions does not
    change this payload. Adding, removing, renaming, or modifying a file does.
    """
    records: list[dict[str, str]] = []
    for item in sorted(files, key=lambda row: str(row.get("id", ""))):
        record = {field: _normalize(item.get(field)) for field in FORENSIC_FIELDS}
        records.append(record)
    return {"files": records}


def forensic_integrity_hash(files: list[dict[str, Any]]) -> str:
    """SHA-256 of the canonical forensic payload (compact JSON, sorted keys)."""
    payload = canonical_forensic_payload(files)
    encoded = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return sha256_bytes(encoded)
