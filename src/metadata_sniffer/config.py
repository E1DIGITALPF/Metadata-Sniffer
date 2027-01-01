"""Runtime configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _env_flag(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_path(name: str, default: str) -> Path:
    return Path(os.environ.get(name, default)).expanduser()


@dataclass(frozen=True)
class Settings:
    """Process-wide settings. All values come from the environment."""

    demo: bool
    credentials_path: Path
    token_path: Path
    output_dir: Path
    host: str
    port: int
    operator: str
    language: str

    @property
    def credentials_present(self) -> bool:
        return self.credentials_path.is_file()

    @property
    def token_present(self) -> bool:
        return self.token_path.is_file()


def load_settings() -> Settings:
    """Load settings from the current process environment."""
    language = os.environ.get("METADATA_SNIFFER_LANG", "en").strip() or "en"
    if language not in {"en", "es", "pt-BR"}:
        language = "en"
    port_raw = os.environ.get("METADATA_SNIFFER_PORT", "8000")
    try:
        port = int(port_raw)
    except ValueError:
        port = 8000
    return Settings(
        demo=_env_flag("METADATA_SNIFFER_DEMO"),
        credentials_path=_env_path("METADATA_SNIFFER_CREDENTIALS", "credentials.json"),
        token_path=_env_path("METADATA_SNIFFER_TOKEN", "token.json"),
        output_dir=_env_path("METADATA_SNIFFER_OUTPUT_DIR", "output"),
        host=os.environ.get("METADATA_SNIFFER_HOST", "127.0.0.1"),
        port=port,
        operator=os.environ.get("METADATA_SNIFFER_OPERATOR", "").strip(),
        language=language,
    )
