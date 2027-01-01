"""Process logging. Extraction events go to stderr; secrets are never logged."""

from __future__ import annotations

import logging
import os


def configure_logging() -> None:
    """Configure root logging once from METADATA_SNIFFER_LOG_LEVEL."""
    level_name = os.environ.get("METADATA_SNIFFER_LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
