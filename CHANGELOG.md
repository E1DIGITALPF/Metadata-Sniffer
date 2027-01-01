# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/).

## [2.0.0](https://github.com/E1DIGITALPF/Metadata-Sniffer/compare/v1.0.0...v2.0.0) (2027-01-01)


### ⚠ BREAKING CHANGES

* **repo:** remove the legacy Flask prototype

### Features

* **cli:** add serve and extract commands ([42c46a4](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/42c46a4b1ee19be1810a22323c219e9a3fab4601))
* **core:** add configuration, identifiers, hashing, and models ([b0a5289](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/b0a5289850f54dd6cc5940d93515462cfd1c6a46))
* **extractor:** add read-only Drive metadata extraction ([2d082eb](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/2d082eb5f5eef693b19231376da234aa387cc11c))
* **reports:** add chain-of-custody JSON CSV HTML and PDF exports ([071ba06](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/071ba067934a1c6d02da111a4d11021a9d641942))
* **ui:** add the local web interface and translations ([4a313da](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/4a313da57d7ebfe55bcdb8c3511dc101e43f69a9))


### Bug Fixes

* indent ([1233d12](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/1233d12933e3672c0047fb20d3d591cfd3ae5f8d))
* requirements.txt to reduce vulnerabilities ([f9141b9](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/f9141b90f242602bdd942725e0a8df62a8b22bd1))
* requirements.txt to reduce vulnerabilities ([537f5ce](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/537f5ce90c58c22274ec14f61fd4e2b8a3faf069))
* requirements.txt to reduce vulnerabilities ([a894a82](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/a894a829ee643b1b3840c4ac503634570b5a2741))
* **security:** confine locale catalogs and export downloads ([723c231](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/723c2316b409e0400b3e38d23aeb1930b6aa2f91))


### Documentation

* publish English README, changelog, and contribution guides ([cfff566](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/cfff566cbf92878ea73d68c836e85c4e3c30f0cd))


### Miscellaneous Chores

* **repo:** remove the legacy Flask prototype ([c6c9dde](https://github.com/E1DIGITALPF/Metadata-Sniffer/commit/c6c9dde7b9f7d09d59f15a1d817c76992613b067))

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
