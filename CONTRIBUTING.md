# Contributing

Thank you for helping improve Metadata Sniffer.

## Development setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Run the demo UI without Google credentials:

```bash
METADATA_SNIFFER_DEMO=1 metadata-sniffer serve --demo --no-browser
```

## Checks

```bash
ruff check src tests
ruff format src tests
mypy src/metadata_sniffer
pytest
```

## Ground rules

- Keep Drive access read-only (`drive.readonly`).
- Never commit `credentials.json`, `token.json`, exported reports, or real case data.
- Use fictional names and `example.com` addresses in fixtures, docs, and screenshots.
- Record timestamps in UTC.
- Add or update tests for extractor, export, and API changes.

## Pull requests

Describe the forensic impact of the change: which metadata fields, hashes, or custody notes are affected.
