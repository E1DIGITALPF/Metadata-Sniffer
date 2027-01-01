"""UI string catalogs. Keys are stable; values are localized."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

LOCALES_DIR = Path(__file__).resolve().parent / "locales"
SUPPORTED = ("en", "es", "pt-BR")


@lru_cache(maxsize=8)
def load_catalog(language: str) -> dict[str, str]:
    lang = language if language in SUPPORTED else "en"
    path = LOCALES_DIR / f"{lang}.json"
    fallback_raw = json.loads((LOCALES_DIR / "en.json").read_text(encoding="utf-8"))
    fallback = {str(key): str(value) for key, value in fallback_raw.items()}
    if lang == "en":
        return fallback
    localized_raw = json.loads(path.read_text(encoding="utf-8"))
    merged = dict(fallback)
    merged.update({str(key): str(value) for key, value in localized_raw.items()})
    return merged
