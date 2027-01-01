"""In-memory Drive used for demo mode, screenshots, and tests.

All names, emails, and identifiers are fictional. Nothing here refers to a real
person, mailbox, or Google Drive object.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any

DEMO_FOLDER_ID = "demoFolderNorthbridge0001"
DEMO_USER = {
    "emailAddress": "examiner.demo@example.com",
    "displayName": "Demo Examiner",
}

_OWNERS = {
    "alex": {"displayName": "Alex Rivera", "emailAddress": "alex.rivera@example.com"},
    "morgan": {"displayName": "Morgan Chen", "emailAddress": "morgan.chen@example.com"},
    "samira": {"displayName": "Samira Okonkwo", "emailAddress": "samira.okonkwo@example.com"},
    "jordan": {"displayName": "Jordan Hale", "emailAddress": "jordan.hale@example.com"},
}


def _file(
    *,
    file_id: str,
    name: str,
    mime: str,
    parent: str,
    created: str,
    modified: str,
    owner: str,
    modifier: str,
    size: str | None = None,
    md5: str | None = None,
    sha256: str | None = None,
    trashed: bool = False,
    shared: bool = True,
    description: str = "",
    viewed: str | None = None,
) -> dict[str, Any]:
    record: dict[str, Any] = {
        "id": file_id,
        "name": name,
        "mimeType": mime,
        "createdTime": created,
        "modifiedTime": modified,
        "viewedByMeTime": viewed,
        "owners": [_OWNERS[owner]],
        "lastModifyingUser": _OWNERS[modifier],
        "sharingUser": _OWNERS["jordan"],
        "parents": [parent],
        "webViewLink": f"https://drive.google.com/file/d/{file_id}/view",
        "shared": shared,
        "trashed": trashed,
        "starred": False,
        "description": description,
        "version": "3",
        "headRevisionId": f"{file_id}-rev3",
        "driveId": "",
    }
    if size is not None:
        record["size"] = size
    if md5 is not None:
        record["md5Checksum"] = md5
        record["sha1Checksum"] = md5 + "aa"
    if sha256 is not None:
        record["sha256Checksum"] = sha256
    return record


def demo_catalog() -> dict[str, Any]:
    """Return the fictional case catalog."""
    root = DEMO_FOLDER_ID
    evidence = "demoFolderEvidence0002"
    correspondence = "demoFolderMail0003"
    files = [
        _file(
            file_id=root,
            name="DEMO CASE FILE — Northbridge v Harbor & Pine",
            mime="application/vnd.google-apps.folder",
            parent="demoRootDrive0000",
            created="2024-09-02T13:10:00.000Z",
            modified="2025-01-18T16:42:00.000Z",
            owner="jordan",
            modifier="jordan",
            shared=True,
            description="Fictional shared folder used only for product demos.",
        ),
        _file(
            file_id=evidence,
            name="01 Evidence",
            mime="application/vnd.google-apps.folder",
            parent=root,
            created="2024-09-02T13:12:00.000Z",
            modified="2024-12-04T09:20:00.000Z",
            owner="jordan",
            modifier="alex",
        ),
        _file(
            file_id=correspondence,
            name="02 Correspondence",
            mime="application/vnd.google-apps.folder",
            parent=root,
            created="2024-09-02T13:13:00.000Z",
            modified="2025-01-18T16:42:00.000Z",
            owner="jordan",
            modifier="morgan",
        ),
        _file(
            file_id="demoFileComplaint0004",
            name="Complaint_Draft_v3.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            parent=evidence,
            created="2024-09-04T10:01:00.000Z",
            modified="2024-11-19T18:22:11.000Z",
            owner="jordan",
            modifier="jordan",
            size="184320",
            md5="d41d8cd98f00b204e9800998ecf8427e",
            sha256="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
            viewed="2025-01-10T08:00:00.000Z",
            description="Working draft. Fictional sample.",
        ),
        _file(
            file_id="demoFilePayroll0005",
            name="Payroll_Summary_2024.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            parent=evidence,
            created="2024-10-12T14:40:00.000Z",
            modified="2024-12-01T11:05:00.000Z",
            owner="alex",
            modifier="alex",
            size="96256",
            md5="0cc175b9c0f1b6a831c399e269772661",
            sha256="2c624232cdd221771294dfbb310aca000a0df6ac8b66b696d90ef06fdefb64a3",
        ),
        _file(
            file_id="demoFileTermSheet0006",
            name="Settlement_Term_Sheet.pdf",
            mime="application/pdf",
            parent=evidence,
            created="2025-01-08T09:15:00.000Z",
            modified="2025-01-18T16:42:00.000Z",
            owner="jordan",
            modifier="morgan",
            size="245760",
            md5="92eb5ffee6ae2fec3ad71c777531578f",
            sha256="fcde2b2edba56bf408601fb721fe9b5c338d10ee429ea04fae5511b68fbf8fb9",
        ),
        _file(
            file_id="demoFileNotes0007",
            name="Meeting_Notes_2024-11-02",
            mime="application/vnd.google-apps.document",
            parent=correspondence,
            created="2024-11-02T19:00:00.000Z",
            modified="2024-11-03T08:12:00.000Z",
            owner="morgan",
            modifier="morgan",
        ),
        _file(
            file_id="demoFilePhoto0008",
            name="Warehouse_Bay_4.jpg",
            mime="image/jpeg",
            parent=evidence,
            created="2024-10-28T07:33:00.000Z",
            modified="2024-10-28T07:33:00.000Z",
            owner="samira",
            modifier="samira",
            size="2516582",
            md5="5d41402abc4b2a76b9719d911017c592",
            sha256="2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824",
        ),
        _file(
            file_id="demoFileTrashed0009",
            name="Old_Offer_Letter_DRAFT.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            parent=correspondence,
            created="2024-09-20T12:00:00.000Z",
            modified="2024-09-21T12:00:00.000Z",
            owner="alex",
            modifier="alex",
            size="22016",
            md5="7d793037a0760186574b0282f2f435e7",
            trashed=True,
        ),
        _file(
            file_id="demoFileTimeline0010",
            name="Chronology_Working_Sheet",
            mime="application/vnd.google-apps.spreadsheet",
            parent=root,
            created="2024-09-10T15:45:00.000Z",
            modified="2025-01-12T10:00:00.000Z",
            owner="jordan",
            modifier="samira",
        ),
    ]
    permissions = {
        item["id"]: [
            {
                "type": "user",
                "role": "owner",
                "emailAddress": item["owners"][0]["emailAddress"],
                "displayName": item["owners"][0]["displayName"],
            },
            {
                "type": "user",
                "role": "writer",
                "emailAddress": "jordan.hale@example.com",
                "displayName": "Jordan Hale",
            },
            {
                "type": "user",
                "role": "reader",
                "emailAddress": "examiner.demo@example.com",
                "displayName": "Demo Examiner",
            },
        ]
        for item in files
    }
    revisions = {
        "demoFileComplaint0004": [
            {
                "id": "demoFileComplaint0004-rev1",
                "modifiedTime": "2024-09-04T10:01:00.000Z",
                "lastModifyingUser": _OWNERS["jordan"],
                "md5Checksum": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
                "size": "120000",
                "originalFilename": "Complaint_Draft_v1.docx",
                "keepForever": True,
            },
            {
                "id": "demoFileComplaint0004-rev2",
                "modifiedTime": "2024-10-15T16:40:00.000Z",
                "lastModifyingUser": _OWNERS["morgan"],
                "md5Checksum": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
                "size": "151552",
                "originalFilename": "Complaint_Draft_v2.docx",
                "keepForever": False,
            },
            {
                "id": "demoFileComplaint0004-rev3",
                "modifiedTime": "2024-11-19T18:22:11.000Z",
                "lastModifyingUser": _OWNERS["jordan"],
                "md5Checksum": "d41d8cd98f00b204e9800998ecf8427e",
                "size": "184320",
                "originalFilename": "Complaint_Draft_v3.docx",
                "keepForever": True,
            },
        ],
        "demoFileTermSheet0006": [
            {
                "id": "demoFileTermSheet0006-rev1",
                "modifiedTime": "2025-01-08T09:15:00.000Z",
                "lastModifyingUser": _OWNERS["jordan"],
                "md5Checksum": "cccccccccccccccccccccccccccccccc",
                "size": "198000",
                "originalFilename": "Settlement_Term_Sheet.pdf",
                "keepForever": False,
            },
            {
                "id": "demoFileTermSheet0006-rev2",
                "modifiedTime": "2025-01-18T16:42:00.000Z",
                "lastModifyingUser": _OWNERS["morgan"],
                "md5Checksum": "92eb5ffee6ae2fec3ad71c777531578f",
                "size": "245760",
                "originalFilename": "Settlement_Term_Sheet.pdf",
                "keepForever": True,
            },
        ],
    }
    return {
        "files": {item["id"]: item for item in files},
        "permissions": permissions,
        "revisions": revisions,
        "user": DEMO_USER,
        "root_id": root,
    }


class MockDriveGateway:
    """DriveGateway backed by the fictional demo catalog."""

    def __init__(self, catalog: dict[str, Any] | None = None) -> None:
        self._catalog = catalog or demo_catalog()

    def get_file(self, file_id: str) -> dict[str, Any]:
        files: dict[str, dict[str, Any]] = self._catalog["files"]
        if file_id not in files:
            raise KeyError(f"Unknown demo file id: {file_id}")
        return deepcopy(files[file_id])

    def list_page(
        self,
        *,
        query: str | None,
        page_token: str | None,
        page_size: int = 1000,
    ) -> tuple[list[dict[str, Any]], str | None]:
        del page_token, page_size
        files = [deepcopy(item) for item in self._catalog["files"].values()]
        include_trashed = not query or "trashed = false" not in query
        if not include_trashed:
            files = [item for item in files if not item.get("trashed")]
        parent = _parent_from_query(query)
        if parent:
            files = [item for item in files if parent in (item.get("parents") or [])]
        files.sort(key=lambda item: item.get("createdTime") or "")
        return files, None

    def list_permissions(self, file_id: str) -> list[dict[str, Any]]:
        permissions = deepcopy(self._catalog["permissions"].get(file_id, []))
        return list(permissions)

    def list_revisions(self, file_id: str) -> list[dict[str, Any]]:
        revisions = deepcopy(self._catalog["revisions"].get(file_id, []))
        return list(revisions)

    def about_user(self) -> dict[str, Any]:
        user = deepcopy(self._catalog["user"])
        return dict(user)


def _parent_from_query(query: str | None) -> str | None:
    if not query:
        return None
    marker = "' in parents"
    if marker not in query:
        return None
    start = query.find("'")
    end = query.find("'", start + 1)
    if start == -1 or end == -1:
        return None
    return query[start + 1 : end]
