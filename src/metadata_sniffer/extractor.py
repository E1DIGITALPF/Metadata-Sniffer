"""Read-only forensic extraction of Drive metadata, paths, ACLs, and revisions."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from metadata_sniffer import __tool_name__, __version__
from metadata_sniffer.drive import DriveGateway
from metadata_sniffer.formatting import file_type_label, format_size, is_folder
from metadata_sniffer.hashing import forensic_integrity_hash
from metadata_sniffer.ids import DriveTarget
from metadata_sniffer.models import (
    CustodyHeader,
    ExtractionResult,
    FileRecord,
    PermissionRecord,
    RevisionRecord,
)
from metadata_sniffer.timeutil import format_drive_timestamp, utc_now_iso

ProgressCallback = Callable[[str, int, int, str], None]
FOLDER_MIME = "application/vnd.google-apps.folder"
logger = logging.getLogger("metadata_sniffer.extractor")


class ExtractionError(RuntimeError):
    """Raised when a target cannot be extracted."""


class MetadataExtractor:
    """Walk a Drive target and assemble a complete forensic snapshot."""

    def __init__(self, gateway: DriveGateway) -> None:
        self.gateway = gateway
        self._path_cache: dict[str, str] = {}
        self._name_cache: dict[str, str] = {}
        self._parent_cache: dict[str, str | None] = {}

    def extract(
        self,
        target: DriveTarget | None,
        *,
        include_trashed: bool = False,
        include_revisions: bool = True,
        examiner: str = "",
        demo: bool = False,
        progress: ProgressCallback | None = None,
        should_stop: Callable[[], bool] | None = None,
    ) -> ExtractionResult:
        """Extract metadata for a folder tree, a single file, or the whole Drive."""
        self._emit(progress, "collecting", 0, 0, "Collecting Drive objects…")
        raw_files = self._collect(target, include_trashed, progress, should_stop)
        if should_stop and should_stop():
            raise ExtractionError("Extraction stopped.")
        if not raw_files:
            raise ExtractionError("No files were found for this target.")

        records: list[FileRecord] = []
        total = len(raw_files)
        for index, raw in enumerate(raw_files, start=1):
            if should_stop and should_stop():
                raise ExtractionError("Extraction stopped.")
            records.append(self._to_record(raw, include_revisions=include_revisions))
            self._emit(
                progress,
                "processing",
                index,
                total,
                f"Processed {index} of {total} objects…",
            )

        records.sort(key=lambda item: item.id)
        dicts = [item.to_dict() for item in records]
        folder_count = sum(1 for item in records if item.is_folder)
        user = self.gateway.about_user()
        examiner_label = examiner or str(user.get("emailAddress") or "unknown examiner")
        target_label = target.id if target else "entire-drive"
        target_kind = target.kind if target else "drive"
        custody = CustodyHeader(
            tool=__tool_name__,
            version=__version__,
            examiner=examiner_label,
            extracted_at_utc=utc_now_iso(),
            timezone="UTC",
            access_mode="read-only",
            scopes=["https://www.googleapis.com/auth/drive.readonly"],
            target=target_label,
            target_kind=target_kind,
            include_trashed=include_trashed,
            include_revisions=include_revisions,
            file_count=len(records) - folder_count,
            folder_count=folder_count,
            forensic_integrity_hash_sha256=forensic_integrity_hash(dicts),
            notes=(
                "Metadata was read from Google Drive without modifying any object. "
                "Timestamps are stored in UTC. The integrity hash covers file identity, "
                "names, types, content timestamps, sizes, checksums, descriptions, and "
                "trash state. Demo data is fictional."
                if demo
                else (
                    "Metadata was read from Google Drive without modifying any object. "
                    "Timestamps are stored in UTC. The integrity hash covers file identity, "
                    "names, types, content timestamps, sizes, checksums, descriptions, and "
                    "trash state."
                )
            ),
        )
        self._emit(progress, "completed", total, total, f"Extracted {total} objects.")
        logger.info(
            "Extracted %s objects from %s (demo=%s)",
            total,
            custody.target,
            demo,
        )
        return ExtractionResult(custody=custody, files=records, demo=demo)

    def _collect(
        self,
        target: DriveTarget | None,
        include_trashed: bool,
        progress: ProgressCallback | None,
        should_stop: Callable[[], bool] | None,
    ) -> list[dict[str, Any]]:
        if target is None:
            return self._list_all(include_trashed, progress, should_stop)

        try:
            root = self.gateway.get_file(target.id)
        except Exception as exc:
            raise ExtractionError(f"Could not open Drive object {target.id}: {exc}") from exc

        if not is_folder(str(root.get("mimeType") or "")):
            return [root]
        collected = [root]
        collected.extend(
            self._walk_folder(target.id, include_trashed, progress, should_stop, visited=set())
        )
        return collected

    def _list_all(
        self,
        include_trashed: bool,
        progress: ProgressCallback | None,
        should_stop: Callable[[], bool] | None,
    ) -> list[dict[str, Any]]:
        query = None if include_trashed else "trashed = false"
        return self._paginate(query, progress, should_stop)

    def _walk_folder(
        self,
        folder_id: str,
        include_trashed: bool,
        progress: ProgressCallback | None,
        should_stop: Callable[[], bool] | None,
        visited: set[str],
    ) -> list[dict[str, Any]]:
        if folder_id in visited:
            return []
        visited.add(folder_id)
        query = f"'{folder_id}' in parents"
        if not include_trashed:
            query += " and trashed = false"
        children = self._paginate(query, progress, should_stop)
        collected: list[dict[str, Any]] = []
        for child in children:
            collected.append(child)
            if is_folder(str(child.get("mimeType") or "")):
                child_id = str(child.get("id") or "")
                if child_id:
                    collected.extend(
                        self._walk_folder(child_id, include_trashed, progress, should_stop, visited)
                    )
        return collected

    def _paginate(
        self,
        query: str | None,
        progress: ProgressCallback | None,
        should_stop: Callable[[], bool] | None,
    ) -> list[dict[str, Any]]:
        collected: list[dict[str, Any]] = []
        page_token: str | None = None
        while True:
            if should_stop and should_stop():
                raise ExtractionError("Extraction stopped.")
            page, page_token = self.gateway.list_page(query=query, page_token=page_token)
            collected.extend(page)
            self._emit(
                progress,
                "collecting",
                len(collected),
                0,
                f"Found {len(collected)} objects so far…",
            )
            if not page_token:
                break
        return collected

    def _to_record(self, raw: dict[str, Any], *, include_revisions: bool) -> FileRecord:
        file_id = str(raw.get("id") or "")
        name = str(raw.get("name") or "Untitled")
        mime = str(raw.get("mimeType") or "")
        owners = raw.get("owners") or []
        owner = owners[0] if owners else {}
        modifier = raw.get("lastModifyingUser") or {}
        sharing = raw.get("sharingUser") or {}
        size = raw.get("size")
        permissions = [
            PermissionRecord(
                type=str(item.get("type") or "unknown"),
                role=str(item.get("role") or "unknown"),
                email=str(item.get("emailAddress") or ""),
                display_name=str(item.get("displayName") or ""),
                domain=str(item.get("domain") or ""),
                deleted=bool(item.get("deleted") or False),
            )
            for item in self.gateway.list_permissions(file_id)
        ]
        revisions: list[RevisionRecord] = []
        if include_revisions and not is_folder(mime):
            for item in self.gateway.list_revisions(file_id):
                user = item.get("lastModifyingUser") or {}
                modified = item.get("modifiedTime")
                revisions.append(
                    RevisionRecord(
                        id=str(item.get("id") or ""),
                        modified_time=modified,
                        modified_time_utc=format_drive_timestamp(modified),
                        last_modifying_user_name=str(user.get("displayName") or ""),
                        last_modifying_user_email=str(user.get("emailAddress") or ""),
                        md5_checksum=str(item.get("md5Checksum") or ""),
                        size_bytes=str(item.get("size") or ""),
                        original_filename=str(item.get("originalFilename") or ""),
                        keep_forever=bool(item.get("keepForever") or False),
                    )
                )
            revisions.sort(key=lambda item: item.modified_time or "")

        created = raw.get("createdTime")
        modified = raw.get("modifiedTime")
        viewed = raw.get("viewedByMeTime")
        return FileRecord(
            id=file_id,
            name=name,
            mime_type=mime,
            file_type=file_type_label(mime),
            full_path=self._resolve_path(file_id, name),
            created_time=created,
            modified_time=modified,
            viewed_by_me_time=viewed,
            created_time_utc=format_drive_timestamp(created),
            modified_time_utc=format_drive_timestamp(modified),
            viewed_by_me_time_utc=format_drive_timestamp(viewed),
            size_bytes=str(size) if size not in (None, "") else "",
            size_formatted=format_size(size if size not in (None, "") else None),
            owner_name=str(owner.get("displayName") or ""),
            owner_email=str(owner.get("emailAddress") or ""),
            last_modifier_name=str(modifier.get("displayName") or ""),
            last_modifier_email=str(modifier.get("emailAddress") or ""),
            sharing_user_email=str(sharing.get("emailAddress") or ""),
            web_view_link=str(raw.get("webViewLink") or ""),
            shared=bool(raw.get("shared") or False),
            trashed=bool(raw.get("trashed") or False),
            starred=bool(raw.get("starred") or False),
            description=str(raw.get("description") or ""),
            md5_checksum=str(raw.get("md5Checksum") or ""),
            sha1_checksum=str(raw.get("sha1Checksum") or ""),
            sha256_checksum=str(raw.get("sha256Checksum") or ""),
            version=str(raw.get("version") or ""),
            head_revision_id=str(raw.get("headRevisionId") or ""),
            parents=[str(parent) for parent in (raw.get("parents") or [])],
            permissions=permissions,
            revisions=revisions,
            is_folder=is_folder(mime),
            drive_id=str(raw.get("driveId") or ""),
        )

    def _resolve_path(self, file_id: str, file_name: str) -> str:
        if file_id in self._path_cache:
            return self._path_cache[file_id]
        parts = [file_name]
        current = file_id
        seen: set[str] = set()
        for _ in range(25):
            parent_id = self._parent_of(current)
            if not parent_id or parent_id in seen:
                break
            seen.add(parent_id)
            parent_name = self._name_of(parent_id)
            if not parent_name:
                break
            parts.insert(0, parent_name)
            current = parent_id
        path = "/".join(parts)
        self._path_cache[file_id] = path
        return path

    def _parent_of(self, file_id: str) -> str | None:
        if file_id in self._parent_cache:
            return self._parent_cache[file_id]
        try:
            meta = self.gateway.get_file(file_id)
        except Exception:
            self._parent_cache[file_id] = None
            return None
        parents = meta.get("parents") or []
        parent = str(parents[0]) if parents else None
        self._parent_cache[file_id] = parent
        self._name_cache[file_id] = str(meta.get("name") or "")
        return parent

    def _name_of(self, file_id: str) -> str:
        cached_name = self._name_cache.get(file_id)
        if cached_name:
            return cached_name
        try:
            meta = self.gateway.get_file(file_id)
        except Exception:
            return ""
        name = str(meta.get("name") or "")
        self._name_cache[file_id] = name
        parents = meta.get("parents") or []
        self._parent_cache[file_id] = str(parents[0]) if parents else None
        return name

    @staticmethod
    def _emit(
        progress: ProgressCallback | None,
        phase: str,
        current: int,
        total: int,
        message: str,
    ) -> None:
        if progress:
            progress(phase, current, total, message)
