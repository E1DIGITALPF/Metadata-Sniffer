"""Metadata Sniffer — read-only forensic metadata extraction for Google Drive."""

from importlib.metadata import PackageNotFoundError, version

__tool_name__ = "Metadata Sniffer"

try:
    # Single source of truth: the version declared in pyproject.toml.
    __version__ = version("metadata-sniffer")
except PackageNotFoundError:  # pragma: no cover - only hit outside an install
    __version__ = "0.0.0"
