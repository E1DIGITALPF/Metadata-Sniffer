# Metadata Sniffer

[![CI](https://github.com/E1DIGITALPF/Metadata-Sniffer/actions/workflows/ci.yml/badge.svg)](https://github.com/E1DIGITALPF/Metadata-Sniffer/actions/workflows/ci.yml)
[![CodeQL](https://github.com/E1DIGITALPF/Metadata-Sniffer/actions/workflows/codeql.yml/badge.svg)](https://github.com/E1DIGITALPF/Metadata-Sniffer/actions/workflows/codeql.yml)
[![codecov](https://codecov.io/gh/E1DIGITALPF/Metadata-Sniffer/branch/main/graph/badge.svg)](https://codecov.io/gh/E1DIGITALPF/Metadata-Sniffer)
[![Python](https://img.shields.io/badge/python-3.11%2B-1e3a4c)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-2f5d50)](LICENSE)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-yellow.svg)](https://www.conventionalcommits.org)

Read-only forensic metadata extraction for Google Drive. Metadata Sniffer records file identity, paths, owners, editors, permissions, checksums, and revision history, then writes a chain-of-custody export for legal review.

Screenshots and the demo catalog use **fictional** names, `example.com` addresses, and fake Drive IDs.

![Desktop results view with fictional demo data](docs/screenshots/desktop-results.png)

![Mobile results view with fictional demo data](docs/screenshots/mobile-results.png)

## Features

- OAuth 2.0 with the read-only scope `drive.readonly`
- Drive file URLs, folder URLs, Docs/Sheets/Slides links, or raw IDs
- Recursive folder walks, including shared drives
- Full paths, owners, last editors, ACL entries, and checksums when Drive provides them
- Revision timeline with editor, UTC timestamp, and checksum
- Deterministic SHA-256 integrity hash over content-bearing fields
- JSON, CSV, HTML, and PDF exports with a chain-of-custody header
- Local web UI in English, Spanish, and Brazilian Portuguese, plus a CLI
- Demo mode with a fictional case catalog

## Architecture

```mermaid
flowchart LR
  UI[Local web UI] --> API[FastAPI]
  CLI[CLI] --> Core[Extractor]
  API --> Core
  Core --> GW{Drive gateway}
  GW --> Google[Google Drive API]
  GW --> Demo[Fictional mock catalog]
  Core --> Export[JSON / CSV / HTML / PDF]
  Export --> Hash[SHA-256 custody hashes]
```

| Layer | Role |
| --- | --- |
| `metadata_sniffer.extractor` | Walks the target, rebuilds paths, loads ACLs and revisions |
| `metadata_sniffer.drive` | Read-only Google adapter |
| `metadata_sniffer.mock_drive` | Fictional catalog for demo mode and tests |
| `metadata_sniffer.exporters` | Reproducible exports and artifact hashes |
| `metadata_sniffer.web` | Local UI and JSON API |
| `metadata_sniffer.cli` | `serve` and `extract` commands |

The package version lives in `pyproject.toml`. `__version__`, `metadata-sniffer --version`, the UI, and every custody header read that value.

## Quick start

```bash
git clone https://github.com/E1DIGITALPF/Metadata-Sniffer.git
cd Metadata-Sniffer
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
METADATA_SNIFFER_DEMO=1 metadata-sniffer serve --demo
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000), keep the demo folder ID, and start an extraction.

```bash
metadata-sniffer extract --demo --output demo_case
metadata-sniffer --version
```

## Docker

```bash
docker build -t metadata-sniffer .
docker run --rm -p 8000:8000 \
  -e METADATA_SNIFFER_DEMO=1 \
  -v "$PWD/output:/data/output" \
  metadata-sniffer
```

The image runs as a non-root user, listens on port 8000, and exposes `/healthz`.

## Google OAuth credentials

1. Open [Google Cloud Console](https://console.cloud.google.com/).
2. Create a project and enable the [Google Drive API](https://console.cloud.google.com/apis/library/drive.googleapis.com).
3. Configure the OAuth consent screen. For personal use, keep the app in Testing and add your account as a test user.
4. Create an OAuth client of type **Desktop app**.
5. Save the downloaded JSON as `credentials.json`, or upload it from the UI.
6. On first extraction, grant **read-only** Drive access. The token is stored locally as `token.json` with mode `0600`.

A clearly fake template lives in [`credentials.example.json`](credentials.example.json). Never commit a real client file.

## Security model

- Processing stays on the examiner's machine.
- Drive access is read-only.
- `credentials.json`, `token.json`, `.env`, and `output/` are gitignored.
- Demo data is fictional and safe to screenshot.
- Use the tool only on material you are authorized to inspect.
- See [SECURITY.md](SECURITY.md).

## Limitations

- Native Google Docs files often have no MD5 or SHA-256 checksum.
- Revision history depends on Drive retaining revisions for that file and role.
- `viewedByMeTime` is the signed-in user's last view, not a complete access log.
- The UI is a local single-user app.
- Live Google OAuth is not exercised in CI; tests mock the Drive gateway.

## Development

```bash
pip install -e ".[dev]"
pre-commit install
ruff check src tests scripts
ruff format --check src tests scripts
mypy src/metadata_sniffer
pytest --cov=metadata_sniffer --cov-fail-under=85
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md), and [docs/branch-protection.md](docs/branch-protection.md).

## Roadmap

- Optional hosted demo that serves only the fictional catalog
- Signed export bundles
- Additional report locales

## License

MIT. See [LICENSE](LICENSE). The previous README already described the project as MIT; this repository now includes the license text.

## Disclaimer

This software is provided as-is. It is an aid for authorized review, not a substitute for a qualified forensic examiner or legal advice.
