# Changelog

## 2.0.0 — 2027-01-01

- Rebuilt the tool as an installable Python package with a typed core.
- Added a local FastAPI UI with inventory, revision timeline, object detail, and exports.
- Restored full Drive paths, ACL entries, checksums, and revision history.
- Standardized timestamps on UTC and added a chain-of-custody header.
- Added JSON, CSV, HTML, and PDF exports with artifact SHA-256 hashes.
- Added demo mode with fictional sample data for local review and screenshots.
- Added tests, Ruff, mypy, Docker, and GitHub Actions CI.

## 1.0.0 — 2026-01-10

- Initial forensic extractor with Flask UI, CLI, and CSV/JSON/PDF output.
