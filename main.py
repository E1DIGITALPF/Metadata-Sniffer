"""Compatibility entry point. Prefer ``metadata-sniffer`` or ``python -m metadata_sniffer``."""

from metadata_sniffer.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
