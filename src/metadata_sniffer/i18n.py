"""UI string catalogs. Keys are stable; values are localized."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

LOCALES_DIR = Path(__file__).resolve().parent / "locales"
SUPPORTED = ("en", "es", "pt-BR")
_CATALOG_FILES: dict[str, Path] = {
    "en": LOCALES_DIR / "en.json",
    "es": LOCALES_DIR / "es.json",
    "pt-BR": LOCALES_DIR / "pt-BR.json",
}


def _read_catalog(path: Path) -> dict[str, str]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return {str(key): str(value) for key, value in raw.items()}


@lru_cache(maxsize=8)
def load_catalog(language: str) -> dict[str, str]:
    """Load a catalog from a fixed filename map. Unknown languages fall back to English."""
    path = _CATALOG_FILES.get(language, _CATALOG_FILES["en"])
    fallback = _read_catalog(_CATALOG_FILES["en"])
    if path == _CATALOG_FILES["en"]:
        return fallback
    merged = dict(fallback)
    merged.update(_read_catalog(path))
    return merged
