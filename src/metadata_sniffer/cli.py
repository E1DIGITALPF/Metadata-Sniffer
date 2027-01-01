"""Command-line interface for Metadata Sniffer."""

from __future__ import annotations

import argparse
import logging
import sys
import webbrowser
from threading import Timer

from metadata_sniffer import __version__
from metadata_sniffer.auth import AuthError, build_drive_service
from metadata_sniffer.config import load_settings
from metadata_sniffer.drive import GoogleDriveGateway
from metadata_sniffer.exporters import ExportBundle
from metadata_sniffer.extractor import ExtractionError, MetadataExtractor
from metadata_sniffer.ids import parse_drive_target
from metadata_sniffer.logging_setup import configure_logging
from metadata_sniffer.mock_drive import DEMO_FOLDER_ID, MockDriveGateway


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="metadata-sniffer",
        description="Read-only forensic metadata extractor for Google Drive.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command")

    serve = sub.add_parser("serve", help="Start the local web UI")
    serve.add_argument("--demo", action="store_true", help="Use the fictional demo catalog")
    serve.add_argument("--host", default=None)
    serve.add_argument("--port", type=int, default=None)
    serve.add_argument("--no-browser", action="store_true")

    extract = sub.add_parser("extract", help="Run a headless extraction")
    extract.add_argument("--target", "-t", default=None, help="Drive URL or ID")
    extract.add_argument("--output", "-o", default="forensic_metadata")
    extract.add_argument("--include-trashed", action="store_true")
    extract.add_argument("--no-revisions", action="store_true")
    extract.add_argument("--demo", action="store_true")
    extract.add_argument(
        "--format",
        choices=("all", "json", "csv", "html", "pdf"),
        default="all",
    )
    return parser


logger = logging.getLogger("metadata_sniffer.cli")


def main(argv: list[str] | None = None) -> int:
    configure_logging()
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        serve_parser = argparse.ArgumentParser(add_help=False)
        serve_parser.add_argument("--demo", action="store_true")
        serve_parser.add_argument("--host", default=None)
        serve_parser.add_argument("--port", type=int, default=None)
        serve_parser.add_argument("--no-browser", action="store_true")
        serve_args, _unknown = serve_parser.parse_known_args(argv)
        return _serve(serve_args)
    if args.command == "serve":
        return _serve(args)
    if args.command == "extract":
        return _extract(args)
    parser.print_help()
    return 2


def _serve(args: argparse.Namespace) -> int:
    import os

    import uvicorn

    from metadata_sniffer.web.app import create_app

    if args.demo:
        os.environ["METADATA_SNIFFER_DEMO"] = "1"
    settings = load_settings()
    host = args.host or settings.host
    port = args.port or settings.port
    if not args.no_browser:
        Timer(1.0, lambda: webbrowser.open(f"http://{host}:{port}")).start()
    uvicorn.run(create_app(settings), host=host, port=port, log_level="info")
    return 0


def _extract(args: argparse.Namespace) -> int:
    settings = load_settings()
    demo = bool(args.demo or settings.demo)
    target_raw = args.target
    if demo and not target_raw:
        target_raw = DEMO_FOLDER_ID
    target = parse_drive_target(target_raw) if target_raw else None
    if target_raw and target is None:
        print("Could not parse a Drive file or folder ID.", file=sys.stderr)
        return 2
    try:
        gateway: MockDriveGateway | GoogleDriveGateway
        if demo:
            gateway = MockDriveGateway()
            examiner = settings.operator or "Demo Examiner"
        else:
            service = build_drive_service(settings.credentials_path, settings.token_path)
            gateway = GoogleDriveGateway(service)
            examiner = settings.operator
        extractor = MetadataExtractor(gateway)
        result = extractor.extract(
            target,
            include_trashed=args.include_trashed,
            include_revisions=not args.no_revisions,
            examiner=examiner,
            demo=demo,
            progress=lambda phase, current, total, message: print(f"[{phase}] {message}"),
        )
        bundle = ExportBundle(settings.output_dir, args.output)
        artifacts = bundle.write_all(result)
    except (AuthError, ExtractionError) as exc:
        logger.error("%s", exc)
        print(str(exc), file=sys.stderr)
        return 1

    print(f"Integrity SHA-256: {result.custody.forensic_integrity_hash_sha256}")
    wanted = ("json", "csv", "html", "pdf") if args.format == "all" else (args.format,)
    for fmt in wanted:
        info = artifacts[fmt]
        print(f"{fmt}: {info['path']}  sha256={info['sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
