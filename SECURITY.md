# Security policy

## Supported versions

Security fixes are applied to the latest `2.x` release.

## Reporting a vulnerability

Please open a private GitHub security advisory on this repository, or contact the maintainer through the repository owner. Do not file a public issue that includes credentials, tokens, or case material.

## Handling secrets

- OAuth client files (`credentials.json`) and user tokens (`token.json`) stay on the examiner's machine.
- The application requests only `https://www.googleapis.com/auth/drive.readonly`.
- Demo mode never contacts Google.
- Exports can contain privileged metadata. Store the `output/` directory as case material.

## Scope

This project is a local forensic aid. It is not a hosted multi-tenant service. Bind the UI to localhost unless you have a separate access-control plan.
