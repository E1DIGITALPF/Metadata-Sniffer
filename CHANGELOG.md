# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [2.0.0] - 2027-01-01

### Changed

- Rebuilt the tool as an installable Python package with a typed core.
- Replaced the Flask prototype with a local FastAPI UI and a packaged CLI.
- Standardized timestamps on UTC and added a chain-of-custody header.

### Added

- Full Drive paths, ACL entries, checksums, and revision history.
- JSON, CSV, HTML, and PDF exports with artifact SHA-256 hashes.
- Demo mode with fictional sample data.
- Tests, Ruff, mypy, Docker, Conventional Commit checks, and GitHub Actions CI.

## [1.0.0] - 2026-01-10

### Added

- Initial forensic extractor with Flask UI, CLI, and CSV/JSON/PDF output.
