"""Parse Google Drive file and folder identifiers from URLs or raw IDs."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal
from urllib.parse import parse_qs, urlparse

TargetKind = Literal["file", "folder", "unknown"]

_ID_RE = re.compile(r"^[A-Za-z0-9_-]{10,}$")
_PATH_PATTERNS: tuple[tuple[re.Pattern[str], TargetKind], ...] = (
    (re.compile(r"/drive/(?:u/\d+/)?folders/([A-Za-z0-9_-]+)"), "folder"),
    (re.compile(r"/file/d/([A-Za-z0-9_-]+)"), "file"),
    (re.compile(r"/document/d/([A-Za-z0-9_-]+)"), "file"),
    (re.compile(r"/spreadsheets/d/([A-Za-z0-9_-]+)"), "file"),
    (re.compile(r"/presentation/d/([A-Za-z0-9_-]+)"), "file"),
    (re.compile(r"/forms/d/([A-Za-z0-9_-]+)"), "file"),
)


@dataclass(frozen=True)
class DriveTarget:
    """A resolved Drive file or folder identifier."""

    id: str
    kind: TargetKind
    source: str


def parse_drive_target(value: str | None) -> DriveTarget | None:
    """Extract a Drive ID from a URL or accept a bare identifier.

    Supported inputs include folder links, file links, Docs/Sheets/Slides URLs,
    ``open?id=`` links, and raw IDs. Returns ``None`` when nothing usable is found.
    """
    if value is None:
        return None
    raw = value.strip()
    if not raw:
        return None

    if "://" not in raw and "/" not in raw and "?" not in raw:
        if _ID_RE.match(raw):
            return DriveTarget(id=raw, kind="unknown", source=raw)
        return None

    parsed = urlparse(raw)
    host = (parsed.netloc or "").lower()
    if host and "google.com" not in host and "googleusercontent.com" not in host:
        return None

    for pattern, kind in _PATH_PATTERNS:
        match = pattern.search(parsed.path)
        if match:
            return DriveTarget(id=match.group(1), kind=kind, source=raw)

    query = parse_qs(parsed.query)
    for key in ("id", "folder"):
        candidates = query.get(key) or []
        if candidates and _ID_RE.match(candidates[0]):
            query_kind: TargetKind = "folder" if key == "folder" else "unknown"
            return DriveTarget(id=candidates[0], kind=query_kind, source=raw)

    return None
