"""OAuth 2.0 authentication against Google Drive with a read-only scope."""

from __future__ import annotations

import contextlib
import json
import os
from pathlib import Path
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import Resource, build
from googleapiclient.errors import HttpError

SCOPES: tuple[str, ...] = ("https://www.googleapis.com/auth/drive.readonly",)


class AuthError(RuntimeError):
    """Raised when Google authentication cannot be completed."""


def _write_token(path: Path, creds: Credentials) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(creds.to_json(), encoding="utf-8")  # type: ignore[no-untyped-call]
    with contextlib.suppress(OSError):
        os.chmod(path, 0o600)


def load_credentials(credentials_path: Path, token_path: Path) -> Credentials:
    """Load a stored token or run the installed-app OAuth flow."""
    if not credentials_path.is_file():
        raise AuthError(
            f"OAuth client file not found: {credentials_path}. "
            "Download a Desktop client JSON from Google Cloud Console."
        )

    creds: Credentials | None = None
    if token_path.is_file():
        try:
            creds = Credentials.from_authorized_user_file(  # type: ignore[no-untyped-call]
                str(token_path), list(SCOPES)
            )
        except (OSError, ValueError, json.JSONDecodeError):
            creds = None

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())  # type: ignore[no-untyped-call]
            _write_token(token_path, creds)
            return creds
        except Exception:
            creds = None

    try:
        flow = InstalledAppFlow.from_client_secrets_file(str(credentials_path), list(SCOPES))
        creds = flow.run_local_server(port=0, prompt="consent")
    except Exception as exc:
        raise AuthError(f"Google authorization failed: {exc}") from exc

    if creds is None:
        raise AuthError("Google authorization returned no credentials.")
    _write_token(token_path, creds)
    return creds


def build_drive_service(credentials_path: Path, token_path: Path) -> Resource:
    """Return an authenticated Drive v3 service."""
    creds = load_credentials(credentials_path, token_path)
    try:
        return build("drive", "v3", credentials=creds, cache_discovery=False)
    except HttpError as exc:
        raise AuthError(f"Could not build the Drive service: {exc}") from exc


def validate_client_secrets(payload: dict[str, Any]) -> None:
    """Reject uploads that are not Google OAuth client JSON."""
    block = payload.get("installed") or payload.get("web")
    if not isinstance(block, dict):
        raise AuthError("The file is not a Google OAuth client JSON (missing installed/web).")
    if not block.get("client_id") or not block.get("client_secret"):
        raise AuthError("The OAuth client JSON is missing client_id or client_secret.")


def current_user_email(service: Resource) -> str:
    """Return the authenticated account email, or an empty string."""
    try:
        about = service.about().get(fields="user(emailAddress,displayName)").execute()
    except HttpError:
        return ""
    user = about.get("user") or {}
    return str(user.get("emailAddress") or "")
