import pytest

from metadata_sniffer.auth import AuthError, validate_client_secrets


def test_validate_client_secrets_accepts_installed() -> None:
    validate_client_secrets(
        {"installed": {"client_id": "demo.apps.googleusercontent.com", "client_secret": "fake"}}
    )


def test_validate_client_secrets_rejects_garbage() -> None:
    with pytest.raises(AuthError):
        validate_client_secrets({"hello": "world"})
