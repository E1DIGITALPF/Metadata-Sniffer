# Contributing

Thank you for helping improve Metadata Sniffer.

## Development setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install
pre-commit install --hook-type commit-msg
```

Run the demo UI without Google credentials:

```bash
METADATA_SNIFFER_DEMO=1 metadata-sniffer serve --demo --no-browser
```

## Checks

```bash
ruff check src tests scripts
ruff format src tests scripts
mypy src/metadata_sniffer
pytest --cov=metadata_sniffer --cov-fail-under=85
```

## Conventional Commits

Commit messages and pull request titles must follow [Conventional Commits](https://www.conventionalcommits.org/):

```text
<type>(optional-scope): <imperative summary>
```

Allowed types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.

Examples:

- `feat(extractor): collect Drive revision history`
- `fix(security): load locale files from a fixed path map`
- `docs: describe the OAuth setup`

Use `feat!:` or a `BREAKING CHANGE:` footer for incompatible changes. CI rejects pull request titles and commits that do not match this convention. Releases and `CHANGELOG.md` are generated from these messages.

## Ground rules

- Keep Drive access read-only (`drive.readonly`).
- Never commit `credentials.json`, `token.json`, exported reports, or real case data.
- Use fictional names and `example.com` addresses in fixtures, docs, and screenshots.
- Record timestamps in UTC.
- Add or update tests for extractor, export, and API changes.
- Keep repository documentation in English. UI translations belong in `src/metadata_sniffer/locales/`.

## Pull requests

Describe the forensic impact of the change: which metadata fields, hashes, or custody notes are affected.
