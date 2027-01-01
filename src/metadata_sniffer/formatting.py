"""Human-readable labels for MIME types and byte sizes."""

from __future__ import annotations

MIME_LABELS: dict[str, str] = {
    "application/vnd.google-apps.folder": "Folder",
    "application/vnd.google-apps.document": "Google Docs",
    "application/vnd.google-apps.spreadsheet": "Google Sheets",
    "application/vnd.google-apps.presentation": "Google Slides",
    "application/vnd.google-apps.form": "Google Forms",
    "application/pdf": "PDF",
    "image/jpeg": "JPEG Image",
    "image/png": "PNG Image",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "Word",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "Excel",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": "PowerPoint",
    "text/plain": "Text",
    "text/csv": "CSV",
}


def file_type_label(mime_type: str) -> str:
    """Return a short label for a MIME type."""
    if mime_type in MIME_LABELS:
        return MIME_LABELS[mime_type]
    if "/" in mime_type:
        return mime_type.split("/", 1)[1].upper()
    return mime_type or "Unknown"


def format_size(size_bytes: str | int | None) -> str:
    """Format a byte count for display. Folders and native Docs often have no size."""
    if size_bytes in (None, "", "0", 0):
        if size_bytes in ("0", 0):
            return "0 B"
        return "N/A"
    try:
        size = float(size_bytes)
    except (TypeError, ValueError):
        return str(size_bytes)
    units = ("B", "KB", "MB", "GB", "TB")
    for unit in units:
        if size < 1024.0:
            return f"{size:.2f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024.0
    return f"{size:.2f} PB"


def is_folder(mime_type: str) -> bool:
    return mime_type == "application/vnd.google-apps.folder"
