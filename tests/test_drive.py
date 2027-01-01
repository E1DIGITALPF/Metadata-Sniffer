from typing import Any

from googleapiclient.errors import HttpError

from metadata_sniffer.drive import GoogleDriveGateway


class _Call:
    def __init__(self, payload: dict[str, Any] | Exception) -> None:
        self.payload = payload

    def execute(self) -> dict[str, Any]:
        if isinstance(self.payload, Exception):
            raise self.payload
        return self.payload


class _Files:
    def get(self, **kwargs: Any) -> _Call:
        return _Call({"id": kwargs["fileId"], "name": "Notes"})

    def list(self, **kwargs: Any) -> _Call:
        del kwargs
        return _Call({"files": [{"id": "a", "name": "A"}], "nextPageToken": None})


class _Permissions:
    def list(self, **kwargs: Any) -> _Call:
        del kwargs
        return _Call({"permissions": [{"type": "user", "role": "owner"}]})


class _Revisions:
    def list(self, **kwargs: Any) -> _Call:
        del kwargs
        return _Call({"revisions": [{"id": "r1"}]})


class _About:
    def get(self, **kwargs: Any) -> _Call:
        del kwargs
        return _Call({"user": {"emailAddress": "examiner.demo@example.com"}})


class _Service:
    def files(self) -> _Files:
        return _Files()

    def permissions(self) -> _Permissions:
        return _Permissions()

    def revisions(self) -> _Revisions:
        return _Revisions()

    def about(self) -> _About:
        return _About()


class _DeniedPermissions(_Permissions):
    def list(self, **kwargs: Any) -> _Call:
        del kwargs
        response = type("Resp", (), {"status": 403, "reason": "denied"})()
        return _Call(HttpError(response, b"denied"))


class _DeniedService(_Service):
    def permissions(self) -> _Permissions:
        return _DeniedPermissions()

    def revisions(self) -> _Revisions:
        class _Denied(_Revisions):
            def list(self, **kwargs: Any) -> _Call:
                del kwargs
                response = type("Resp", (), {"status": 403, "reason": "denied"})()
                return _Call(HttpError(response, b"denied"))

        return _Denied()

    def about(self) -> _About:
        class _DeniedAbout(_About):
            def get(self, **kwargs: Any) -> _Call:
                del kwargs
                response = type("Resp", (), {"status": 403, "reason": "denied"})()
                return _Call(HttpError(response, b"denied"))

        return _DeniedAbout()


def test_google_gateway_reads_metadata() -> None:
    gateway = GoogleDriveGateway(_Service())
    assert gateway.get_file("abc")["name"] == "Notes"
    files, token = gateway.list_page(query="trashed = false", page_token=None)
    assert files[0]["id"] == "a"
    assert token is None
    assert gateway.list_permissions("abc")[0]["role"] == "owner"
    assert gateway.list_revisions("abc")[0]["id"] == "r1"
    assert gateway.about_user()["emailAddress"] == "examiner.demo@example.com"


def test_google_gateway_tolerates_denied_acl_and_revisions() -> None:
    gateway = GoogleDriveGateway(_DeniedService())
    assert gateway.list_permissions("abc") == []
    assert gateway.list_revisions("abc") == []
    assert gateway.about_user() == {}
