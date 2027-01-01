# Metadata Sniffer

[![CI](https://github.com/E1DIGITALPF/Metadata-Sniffer/actions/workflows/ci.yml/badge.svg)](https://github.com/E1DIGITALPF/Metadata-Sniffer/actions/workflows/ci.yml)
[![CodeQL](https://github.com/E1DIGITALPF/Metadata-Sniffer/actions/workflows/codeql.yml/badge.svg)](https://github.com/E1DIGITALPF/Metadata-Sniffer/actions/workflows/codeql.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-1e3a4c)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-2f5d50)](LICENSE)

Read-only forensic metadata extraction for Google Drive. Metadata Sniffer records file identity, paths, owners, editors, permissions, checksums, and revision history, then writes a chain-of-custody export a lawyer can review.

The screenshots and demo catalog use **fictional** names, `example.com` addresses, and fake Drive IDs.

![Desktop results view with fictional demo data](docs/screenshots/desktop-results.png)

![Mobile results view with fictional demo data](docs/screenshots/mobile-results.png)

## Features

- OAuth 2.0 with the read-only scope `drive.readonly`
- Paste a Drive file URL, folder URL, Docs/Sheets/Slides link, or raw ID
- Recursive folder walks, including shared drives (`supportsAllDrives`)
- Full paths, owners, last editors, ACL entries, MD5/SHA-1/SHA-256 when Drive provides them
- Revision timeline with editor, timestamp, and checksum
- UTC timestamps throughout
- Deterministic SHA-256 integrity hash over content-bearing fields
- JSON, CSV, HTML, and PDF exports with a chain-of-custody header
- Local web UI (English, Spanish, Brazilian Portuguese) and a CLI
- Demo mode with a fictional case catalog — no Google account required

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
| `metadata_sniffer.drive` | Read-only Google adapter and in-memory mock |
| `metadata_sniffer.exporters` | Reproducible exports and artifact hashes |
| `metadata_sniffer.web` | Local UI and JSON API |
| `metadata_sniffer.cli` | `serve` and `extract` commands |

## Quick start (local)

```bash
git clone https://github.com/E1DIGITALPF/Metadata-Sniffer.git
cd Metadata-Sniffer
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Review the UI with fictional data:

```bash
METADATA_SNIFFER_DEMO=1 metadata-sniffer serve --demo
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Leave the target as the demo folder ID and start an extraction.

Headless demo export:

```bash
metadata-sniffer extract --demo --output demo_case
```

## Quick start (Docker)

```bash
docker build -t metadata-sniffer .
docker run --rm -p 8000:8000 \
  -e METADATA_SNIFFER_DEMO=1 \
  -v "$PWD/output:/data/output" \
  metadata-sniffer
```

The image listens on `0.0.0.0:8000`. Demo mode still uses only local fictional data.

## Google OAuth credentials

1. Open [Google Cloud Console](https://console.cloud.google.com/).
2. Create a project and enable the [Google Drive API](https://console.cloud.google.com/apis/library/drive.googleapis.com).
3. Configure the OAuth consent screen. For personal use, keep the app in Testing and add your account as a test user.
4. Create an OAuth client of type **Desktop app**.
5. Download the JSON and save it as `credentials.json` in the project root, or upload it from the UI.
6. On first extraction the browser asks you to grant **read-only** Drive access. The token is stored locally as `token.json` with mode `0600`.

A clearly fake template lives in [`credentials.example.json`](credentials.example.json). Never commit a real client file.

Supported target formats:

- `https://drive.google.com/drive/folders/FOLDER_ID`
- `https://drive.google.com/file/d/FILE_ID/view`
- `https://docs.google.com/document/d/FILE_ID/edit`
- `https://drive.google.com/open?id=FILE_ID`
- a bare Drive ID

## CLI

```bash
metadata-sniffer serve --demo
metadata-sniffer extract --target "https://drive.google.com/drive/folders/FOLDER_ID" --output matter_0142
metadata-sniffer extract --demo --include-trashed --format json
```

## Exports and custody

Each run writes:

| File | Purpose |
| --- | --- |
| `*.json` | Full structured snapshot, including custody, permissions, and revisions |
| `*.csv` | Flat inventory for spreadsheets |
| `*.html` | Printable report for counsel |
| `*.pdf` | Paginated report with the integrity hash in the footer |
| `*.manifest.json` | SHA-256 of each artifact |

The custody header records the examiner, UTC time, tool version, read-only scope, target, and integrity hash.

The integrity hash covers file IDs, names, MIME types, created/modified times, sizes, checksums, descriptions, and trash state. Viewing a file does not change it. Renaming, editing, adding, or removing a file does.

## Security and privacy

- Processing stays on the examiner's machine.
- Drive access is read-only.
- `credentials.json`, `token.json`, `.env`, and `output/` are gitignored.
- Demo data is fictional and safe to screenshot.
- Use the tool only on material you are authorized to inspect.

## Limitations

- Native Google Docs files often have no MD5/SHA-256; Drive simply does not expose those checksums.
- Revision history depends on Drive retaining revisions for that file type and sharing role.
- `viewedByMeTime` is the signed-in user's last view, not a complete access log.
- The UI is a local single-user app, not a hosted multi-tenant service.
- Live Google OAuth cannot be exercised in CI; tests mock the Drive gateway.

## Development

```bash
pip install -e ".[dev]"
ruff check src tests
ruff format --check src tests
mypy src/metadata_sniffer
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Español

Metadata Sniffer extrae metadatos de Google Drive en modo solo lectura: rutas, propietarios, editores, permisos, hashes y revisiones. Incluye una interfaz local, exportación JSON/CSV/HTML/PDF y un encabezado de cadena de custodia con hora UTC. El modo demo usa un expediente ficticio.

## Português

O Metadata Sniffer extrai metadados do Google Drive em modo somente leitura: caminhos, proprietários, editores, permissões, hashes e revisões. Inclui interface local, exportação JSON/CSV/HTML/PDF e cabeçalho de cadeia de custódia em UTC. O modo demo usa um caso fictício.

## License

MIT. See [LICENSE](LICENSE). The previous README already described the project as MIT; this file makes that grant explicit.

## Disclaimer

This software is provided as-is. It is an aid for authorized review, not a substitute for a qualified forensic examiner or legal advice.
