"""FastAPI application for the local Metadata Sniffer UI."""

from __future__ import annotations

import contextlib
import json
import logging
import threading
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from starlette.requests import Request

from metadata_sniffer import __version__
from metadata_sniffer.auth import AuthError, build_drive_service, validate_client_secrets
from metadata_sniffer.config import Settings, load_settings
from metadata_sniffer.drive import GoogleDriveGateway
from metadata_sniffer.exporters import ExportBundle
from metadata_sniffer.extractor import ExtractionError, MetadataExtractor
from metadata_sniffer.i18n import SUPPORTED, load_catalog
from metadata_sniffer.ids import parse_drive_target
from metadata_sniffer.jobs import JobStore
from metadata_sniffer.mock_drive import DEMO_FOLDER_ID, MockDriveGateway

WEB_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(WEB_DIR / "templates"))
logger = logging.getLogger("metadata_sniffer.web")


class ExtractRequest(BaseModel):
    target: str | None = None
    output_name: str = "forensic_metadata"
    include_trashed: bool = False
    include_revisions: bool = True
    demo: bool | None = None


class AppState:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or load_settings()
        self.jobs = JobStore()


def create_app(settings: Settings | None = None) -> FastAPI:
    state = AppState(settings)
    app = FastAPI(title="Metadata Sniffer", version=__version__, docs_url=None, redoc_url=None)
    app.state.sniffer = state
    app.mount("/static", StaticFiles(directory=str(WEB_DIR / "static")), name="static")

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request, lang: str | None = Query(default=None)) -> HTMLResponse:
        language = lang if lang in SUPPORTED else state.settings.language
        catalog = load_catalog(language)
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "lang": language,
                "catalog": catalog,
                "catalog_json": json.dumps(catalog, ensure_ascii=False),
                "version": __version__,
                "demo": state.settings.demo,
            },
        )

    @app.get("/api/bootstrap")
    def bootstrap() -> dict[str, Any]:
        settings = state.settings
        return {
            "version": __version__,
            "demo": settings.demo,
            "credentials_present": settings.credentials_present,
            "token_present": settings.token_present,
            "language": settings.language,
            "demo_folder_id": DEMO_FOLDER_ID,
            "scopes": ["https://www.googleapis.com/auth/drive.readonly"],
        }

    @app.get("/api/i18n/{language}")
    def i18n(language: str) -> dict[str, str]:
        if language not in SUPPORTED:
            raise HTTPException(status_code=404, detail="Unsupported language")
        return load_catalog(language)

    @app.post("/api/credentials")
    async def upload_credentials(file: UploadFile = File(...)) -> dict[str, bool]:
        raw = await file.read()
        if len(raw) > 64_000:
            raise HTTPException(status_code=400, detail="Client file is too large.")
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise HTTPException(status_code=400, detail="Client file must be JSON.") from exc
        if not isinstance(payload, dict):
            raise HTTPException(status_code=400, detail="Client file must be a JSON object.")
        try:
            validate_client_secrets(payload)
        except AuthError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        path = state.settings.credentials_path
        path.write_bytes(raw)
        with contextlib.suppress(OSError):
            path.chmod(0o600)
        token = state.settings.token_path
        if token.exists():
            token.unlink()
        return {"success": True}

    @app.post("/api/extract")
    def start_extract(body: ExtractRequest) -> dict[str, str]:
        demo = state.settings.demo if body.demo is None else body.demo
        if not demo and not state.settings.credentials_present:
            raise HTTPException(
                status_code=400,
                detail="Upload an OAuth client file or enable demo mode.",
            )
        target_raw = (body.target or "").strip()
        if demo and not target_raw:
            target_raw = DEMO_FOLDER_ID
        target = parse_drive_target(target_raw) if target_raw else None
        if target_raw and target is None:
            raise HTTPException(
                status_code=400,
                detail="Could not parse a Drive file or folder ID.",
            )
        try:
            state.jobs.begin(body.output_name or "forensic_metadata")
        except RuntimeError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

        thread = threading.Thread(
            target=_run_job,
            args=(state, demo, target, body),
            daemon=True,
        )
        thread.start()
        return {"status": "started"}

    @app.get("/api/status")
    def status() -> dict[str, Any]:
        return state.jobs.snapshot()

    @app.post("/api/stop")
    def stop() -> dict[str, str]:
        state.jobs.request_stop()
        return {"status": "stopping"}

    @app.get("/api/result")
    def result() -> dict[str, Any]:
        extraction = state.jobs.result()
        if extraction is None:
            raise HTTPException(status_code=404, detail="No extraction result is available.")
        payload = extraction.to_dict()
        payload["artifacts"] = state.jobs.artifacts()
        return payload

    @app.get("/api/files/{file_id}")
    def file_detail(file_id: str) -> dict[str, Any]:
        extraction = state.jobs.result()
        if extraction is None:
            raise HTTPException(status_code=404, detail="No extraction result is available.")
        for item in extraction.files:
            if item.id == file_id:
                return item.to_dict()
        raise HTTPException(status_code=404, detail="Object not found in the current result.")

    @app.get("/api/export/{fmt}")
    def export_file(fmt: str) -> FileResponse:
        if fmt not in {"json", "csv", "html", "pdf"}:
            raise HTTPException(status_code=404, detail="Unknown export format.")
        artifacts = state.jobs.artifacts()
        info = artifacts.get(fmt)
        if not info:
            raise HTTPException(status_code=404, detail="Export is not available.")
        path = Path(str(info["path"])).resolve()
        output_root = state.settings.output_dir.resolve()
        if output_root not in path.parents and path != output_root:
            raise HTTPException(status_code=404, detail="Export file is missing.")
        if not path.is_file():
            raise HTTPException(status_code=404, detail="Export file is missing.")
        media = {
            "json": "application/json",
            "csv": "text/csv",
            "html": "text/html",
            "pdf": "application/pdf",
        }[fmt]
        return FileResponse(path, media_type=media, filename=path.name)

    return app


def _run_job(state: AppState, demo: bool, target: Any, body: ExtractRequest) -> None:
    try:
        gateway: MockDriveGateway | GoogleDriveGateway
        if demo:
            gateway = MockDriveGateway()
            examiner = state.settings.operator or "Demo Examiner"
        else:
            service = build_drive_service(
                state.settings.credentials_path,
                state.settings.token_path,
            )
            gateway = GoogleDriveGateway(service)
            examiner = state.settings.operator
        extractor = MetadataExtractor(gateway)
        result = extractor.extract(
            target,
            include_trashed=body.include_trashed,
            include_revisions=body.include_revisions,
            examiner=examiner,
            demo=demo,
            progress=state.jobs.update,
            should_stop=state.jobs.should_stop,
        )
        bundle = ExportBundle(state.settings.output_dir, state.jobs.snapshot()["stem"])
        artifacts = bundle.write_all(result)
        state.jobs.complete(result, artifacts)
    except (AuthError, ExtractionError) as exc:
        logger.warning("Extraction failed: %s", exc)
        state.jobs.fail(str(exc))
    except Exception:
        logger.exception("Unexpected extraction failure")
        state.jobs.fail("Extraction failed. Check the server log for details.")


app = create_app()
