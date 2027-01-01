"""Drive gateway protocol plus Google and in-memory implementations."""

from __future__ import annotations

from typing import Any, Protocol

from googleapiclient.errors import HttpError

FILE_FIELDS = (
    "id, name, mimeType, createdTime, modifiedTime, viewedByMeTime, "
    "size, owners, webViewLink, sharingUser, parents, md5Checksum, "
    "sha1Checksum, sha256Checksum, version, shared, trashed, starred, "
    "description, lastModifyingUser, headRevisionId, driveId"
)

LIST_KWARGS: dict[str, Any] = {
    "supportsAllDrives": True,
    "includeItemsFromAllDrives": True,
    "corpora": "allDrives",
}


class DriveGateway(Protocol):
    """Minimal read-only Drive operations used by the extractor."""

    def get_file(self, file_id: str) -> dict[str, Any]:
        """Return metadata for a single file or folder."""

    def list_page(
        self,
        *,
        query: str | None,
        page_token: str | None,
        page_size: int = 1000,
    ) -> tuple[list[dict[str, Any]], str | None]:
        """Return one page of files and the next page token."""

    def list_permissions(self, file_id: str) -> list[dict[str, Any]]:
        """Return ACL entries for a file. Empty if the API denies the call."""

    def list_revisions(self, file_id: str) -> list[dict[str, Any]]:
        """Return revision metadata. Empty if revisions are unavailable."""

    def about_user(self) -> dict[str, Any]:
        """Return the authenticated user profile."""


class GoogleDriveGateway:
    """Live Google Drive API adapter. All calls are read-only."""

    def __init__(self, service: Any) -> None:
        self._service = service

    def get_file(self, file_id: str) -> dict[str, Any]:
        result: dict[str, Any] = (
            self._service.files()
            .get(fileId=file_id, fields=FILE_FIELDS, supportsAllDrives=True)
            .execute()
        )
        return result

    def list_page(
        self,
        *,
        query: str | None,
        page_token: str | None,
        page_size: int = 1000,
    ) -> tuple[list[dict[str, Any]], str | None]:
        kwargs: dict[str, Any] = {
            "pageSize": page_size,
            "fields": f"nextPageToken, files({FILE_FIELDS})",
            "pageToken": page_token,
            "orderBy": "createdTime",
            **LIST_KWARGS,
        }
        if query:
            kwargs["q"] = query
        response = self._service.files().list(**kwargs).execute()
        files = list(response.get("files") or [])
        return files, response.get("nextPageToken")

    def list_permissions(self, file_id: str) -> list[dict[str, Any]]:
        collected: list[dict[str, Any]] = []
        page_token: str | None = None
        try:
            while True:
                response = (
                    self._service.permissions()
                    .list(
                        fileId=file_id,
                        fields=(
                            "nextPageToken, permissions("
                            "id, type, role, emailAddress, displayName, domain, deleted)"
                        ),
                        pageToken=page_token,
                        supportsAllDrives=True,
                    )
                    .execute()
                )
                collected.extend(response.get("permissions") or [])
                page_token = response.get("nextPageToken")
                if not page_token:
                    break
        except HttpError:
            return collected
        return collected

    def list_revisions(self, file_id: str) -> list[dict[str, Any]]:
        collected: list[dict[str, Any]] = []
        page_token: str | None = None
        try:
            while True:
                response = (
                    self._service.revisions()
                    .list(
                        fileId=file_id,
                        fields=(
                            "nextPageToken, revisions("
                            "id, modifiedTime, lastModifyingUser, md5Checksum, "
                            "size, originalFilename, keepForever)"
                        ),
                        pageToken=page_token,
                    )
                    .execute()
                )
                collected.extend(response.get("revisions") or [])
                page_token = response.get("nextPageToken")
                if not page_token:
                    break
        except HttpError:
            return collected
        return collected

    def about_user(self) -> dict[str, Any]:
        try:
            about: dict[str, Any] = (
                self._service.about().get(fields="user(emailAddress,displayName)").execute()
            )
        except HttpError:
            return {}
        user = about.get("user") or {}
        return dict(user)
