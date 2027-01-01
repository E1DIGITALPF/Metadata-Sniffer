# Branch protection recommendations

These settings are recommendations for `main`. They are not applied automatically.

- Require a pull request before merging.
- Require the `quality`, `docker`, `commits`, and CodeQL checks to pass.
- Require conversation resolution before merging.
- Require linear history if the maintainers prefer squash or rebase merges.
- Do not allow force pushes to `main`.
- Restrict who can push to `main` to repository maintainers.
- Enable secret scanning and push protection.

CODEOWNERS assigns review of every path to `@Paraguanads`.
