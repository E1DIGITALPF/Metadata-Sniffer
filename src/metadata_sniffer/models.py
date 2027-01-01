"""Typed records produced by an extraction run."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class PermissionRecord:
    """A single Drive ACL entry."""

    type: str
    role: str
    email: str = ""
    display_name: str = ""
    domain: str = ""
    deleted: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RevisionRecord:
    """A single Drive revision snapshot."""

    id: str
    modified_time: str | None
    modified_time_utc: str | None
    last_modifying_user_name: str = ""
    last_modifying_user_email: str = ""
    md5_checksum: str = ""
    size_bytes: str = ""
    original_filename: str = ""
    keep_forever: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class FileRecord:
    """Forensic metadata for one Drive file or folder."""

    id: str
    name: str
    mime_type: str
    file_type: str
    full_path: str
    created_time: str | None
    modified_time: str | None
    viewed_by_me_time: str | None
    created_time_utc: str | None
    modified_time_utc: str | None
    viewed_by_me_time_utc: str | None
    size_bytes: str
    size_formatted: str
    owner_name: str
    owner_email: str
    last_modifier_name: str
    last_modifier_email: str
    sharing_user_email: str
    web_view_link: str
    shared: bool
    trashed: bool
    starred: bool
    description: str
    md5_checksum: str
    sha1_checksum: str
    sha256_checksum: str
    version: str
    head_revision_id: str
    parents: list[str]
    permissions: list[PermissionRecord] = field(default_factory=list)
    revisions: list[RevisionRecord] = field(default_factory=list)
    is_folder: bool = False
    drive_id: str = ""

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["permission_count"] = len(self.permissions)
        payload["revision_count"] = len(self.revisions)
        payload["permissions_summary"] = "; ".join(
            f"{item.type}:{item.role}" + (f":{item.email}" if item.email else "")
            for item in self.permissions
        )
        return payload


@dataclass
class CustodyHeader:
    """Chain-of-custody block attached to every export."""

    tool: str
    version: str
    examiner: str
    extracted_at_utc: str
    timezone: str
    access_mode: str
    scopes: list[str]
    target: str
    target_kind: str
    include_trashed: bool
    include_revisions: bool
    file_count: int
    folder_count: int
    forensic_integrity_hash_sha256: str
    notes: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ExtractionResult:
    """Complete result of one extraction, ready to render or export."""

    custody: CustodyHeader
    files: list[FileRecord]
    demo: bool = False

    def files_as_dicts(self) -> list[dict[str, Any]]:
        return [item.to_dict() for item in self.files]

    def to_dict(self) -> dict[str, Any]:
        return {
            "custody": self.custody.to_dict(),
            "files": self.files_as_dicts(),
            "demo": self.demo,
        }
