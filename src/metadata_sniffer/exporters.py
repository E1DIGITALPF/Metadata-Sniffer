"""Export extraction results to JSON, CSV, HTML, and PDF."""

from __future__ import annotations

import csv
import html
import json
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from metadata_sniffer.hashing import sha256_file
from metadata_sniffer.models import ExtractionResult

CSV_COLUMNS: tuple[str, ...] = (
    "id",
    "name",
    "file_type",
    "mime_type",
    "full_path",
    "created_time_utc",
    "modified_time_utc",
    "viewed_by_me_time_utc",
    "created_time",
    "modified_time",
    "size_bytes",
    "size_formatted",
    "owner_name",
    "owner_email",
    "last_modifier_name",
    "last_modifier_email",
    "sharing_user_email",
    "shared",
    "trashed",
    "starred",
    "md5_checksum",
    "sha1_checksum",
    "sha256_checksum",
    "version",
    "head_revision_id",
    "permission_count",
    "permissions_summary",
    "revision_count",
    "web_view_link",
    "description",
    "parents",
    "is_folder",
)


def _safe_stem(name: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch in {"-", "_"} else "_" for ch in name)
    return cleaned.strip("_") or "forensic_metadata"


class ExportBundle:
    """Write every export format and record SHA-256 hashes of the artifacts."""

    def __init__(self, output_dir: Path, stem: str) -> None:
        self.output_dir = output_dir
        self.stem = _safe_stem(stem)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def path_for(self, suffix: str) -> Path:
        return self.output_dir / f"{self.stem}.{suffix}"

    def write_all(self, result: ExtractionResult) -> dict[str, Any]:
        json_path = self.path_for("json")
        csv_path = self.path_for("csv")
        html_path = self.path_for("html")
        pdf_path = self.path_for("pdf")
        write_json(result, json_path)
        write_csv(result, csv_path)
        write_html(result, html_path)
        write_pdf(result, pdf_path)
        artifacts = {
            "json": {"path": str(json_path), "sha256": sha256_file(json_path)},
            "csv": {"path": str(csv_path), "sha256": sha256_file(csv_path)},
            "html": {"path": str(html_path), "sha256": sha256_file(html_path)},
            "pdf": {"path": str(pdf_path), "sha256": sha256_file(pdf_path)},
        }
        manifest = {
            "custody": result.custody.to_dict(),
            "artifacts": artifacts,
        }
        manifest_path = self.path_for("manifest.json")
        manifest_path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        artifacts["manifest"] = {
            "path": str(manifest_path),
            "sha256": sha256_file(manifest_path),
        }
        return artifacts


def write_json(result: ExtractionResult, path: Path) -> None:
    payload = result.to_dict()
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_csv(result: ExtractionResult, path: Path) -> None:
    rows = result.files_as_dicts()
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(CSV_COLUMNS), extrasaction="ignore")
        writer.writeheader()
        for row in sorted(rows, key=lambda item: str(item.get("id", ""))):
            flat = dict(row)
            parents = flat.get("parents") or []
            flat["parents"] = "; ".join(parents) if isinstance(parents, list) else parents
            writer.writerow({column: flat.get(column, "") for column in CSV_COLUMNS})


def write_html(result: ExtractionResult, path: Path) -> None:
    custody = result.custody
    rows_html = []
    for item in result.files:
        rows_html.append(
            "<tr>"
            f"<td>{html.escape(item.name)}</td>"
            f"<td>{html.escape(item.file_type)}</td>"
            f"<td>{html.escape(item.full_path)}</td>"
            f"<td>{html.escape(item.created_time_utc or '')}</td>"
            f"<td>{html.escape(item.modified_time_utc or '')}</td>"
            f"<td>{html.escape(item.owner_email)}</td>"
            f"<td>{html.escape(item.last_modifier_email)}</td>"
            f"<td>{html.escape(item.md5_checksum or '—')}</td>"
            f"<td>{html.escape(item.sha256_checksum or '—')}</td>"
            f"<td>{'yes' if item.trashed else 'no'}</td>"
            "</tr>"
        )
    revision_blocks = []
    for item in result.files:
        if not item.revisions:
            continue
        entries = "".join(
            "<li>"
            f"{html.escape(rev.modified_time_utc or '')} — "
            f"{html.escape(rev.last_modifying_user_email or rev.last_modifying_user_name)} — "
            f"rev {html.escape(rev.id)}"
            f"{' — MD5 ' + html.escape(rev.md5_checksum) if rev.md5_checksum else ''}"
            "</li>"
            for rev in item.revisions
        )
        revision_blocks.append(
            f"<h3>{html.escape(item.name)}</h3><ol class='timeline'>{entries}</ol>"
        )

    demo_banner = (
        "<p class='banner'>DEMO DATA — fictional names, emails, and identifiers. "
        "Not evidence from any real matter.</p>"
        if result.demo
        else ""
    )
    document = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Forensic metadata report — {html.escape(custody.target)}</title>
  <style>
    :root {{ color-scheme: light; }}
    body {{ font-family: "Palatino Linotype", Palatino, Georgia, serif;
           margin: 2.5rem auto; max-width: 1100px; color: #1c1915;
           background: #f6f1e7; line-height: 1.45; }}
    h1, h2, h3 {{ font-weight: 600; }}
    .banner {{ background: #8b3a2a; color: #fff; padding: 0.6rem 0.9rem; }}
    table {{ border-collapse: collapse; width: 100%; background: #fff;
             font-family: "Segoe UI", system-ui, sans-serif; font-size: 0.9rem; }}
    th, td {{ border: 1px solid #c4b8a5; padding: 0.4rem 0.5rem; text-align: left;
              vertical-align: top; }}
    th {{ background: #1e3a4c; color: #f6f1e7; }}
    .custody {{ background: #fff; border: 1px solid #c4b8a5; padding: 1rem 1.2rem; }}
    .hash {{ font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 0.85rem;
             word-break: break-all; }}
    .timeline {{ font-family: "Segoe UI", system-ui, sans-serif; }}
    footer {{ margin-top: 2rem; font-size: 0.85rem; color: #5c564c; }}
  </style>
</head>
<body>
  {demo_banner}
  <h1>Forensic metadata report</h1>
  <p>Google Drive extraction prepared for legal review.</p>
  <section class="custody">
    <h2>Chain of custody</h2>
    <p><strong>Tool:</strong> {html.escape(custody.tool)} {html.escape(custody.version)}</p>
    <p><strong>Examiner:</strong> {html.escape(custody.examiner)}</p>
    <p><strong>Extracted at:</strong> {html.escape(custody.extracted_at_utc)}
       ({html.escape(custody.timezone)})</p>
    <p><strong>Access:</strong> {html.escape(custody.access_mode)} ·
       {html.escape(", ".join(custody.scopes))}</p>
    <p><strong>Target:</strong> {html.escape(custody.target)}
       ({html.escape(custody.target_kind)})</p>
    <p><strong>Objects:</strong> {custody.file_count} files, {custody.folder_count} folders</p>
    <p><strong>Integrity hash (SHA-256):</strong><br>
       <span class="hash">{html.escape(custody.forensic_integrity_hash_sha256)}</span></p>
    <p>{html.escape(custody.notes)}</p>
  </section>
  <h2>Inventory</h2>
  <table>
    <thead>
      <tr>
        <th>Name</th><th>Type</th><th>Path</th><th>Created (UTC)</th>
        <th>Modified (UTC)</th><th>Owner</th><th>Last editor</th>
        <th>MD5</th><th>SHA-256</th><th>Trashed</th>
      </tr>
    </thead>
    <tbody>
      {"".join(rows_html)}
    </tbody>
  </table>
  <h2>Revision timeline</h2>
  {"".join(revision_blocks) or "<p>No revision history was returned for these objects.</p>"}
  <footer>
    This report records metadata supplied by Google Drive at extraction time.
    It does not download file contents. Use only with material you are authorized to inspect.
  </footer>
</body>
</html>
"""
    path.write_text(document, encoding="utf-8")


def write_pdf(result: ExtractionResult, path: Path) -> None:
    styles = getSampleStyleSheet()
    title = ParagraphStyle(
        "ForensicTitle",
        parent=styles["Heading1"],
        fontSize=16,
        alignment=1,
        spaceAfter=10,
        textColor=colors.HexColor("#1e3a4c"),
    )
    heading = ParagraphStyle(
        "ForensicHeading",
        parent=styles["Heading2"],
        fontSize=12,
        spaceBefore=8,
        spaceAfter=6,
        textColor=colors.HexColor("#1e3a4c"),
    )
    body = ParagraphStyle("ForensicBody", parent=styles["Normal"], fontSize=9, leading=12)
    small = ParagraphStyle("ForensicSmall", parent=styles["Normal"], fontSize=8, leading=10)

    custody = result.custody
    story: list[Any] = [
        Paragraph("FORENSIC METADATA REPORT", title),
        Paragraph("Google Drive · read-only extraction", heading),
        Spacer(1, 0.15 * inch),
    ]
    if result.demo:
        story.append(
            Paragraph(
                "<b>DEMO DATA</b> — fictional names, emails, and identifiers. "
                "Not evidence from any real matter.",
                body,
            )
        )
        story.append(Spacer(1, 0.1 * inch))

    custody_rows = [
        ["Tool", f"{custody.tool} {custody.version}"],
        ["Examiner", custody.examiner],
        ["Extracted at", f"{custody.extracted_at_utc} ({custody.timezone})"],
        ["Access", f"{custody.access_mode}; {', '.join(custody.scopes)}"],
        ["Target", f"{custody.target} ({custody.target_kind})"],
        ["Objects", f"{custody.file_count} files, {custody.folder_count} folders"],
        ["Integrity SHA-256", custody.forensic_integrity_hash_sha256],
    ]
    table = Table(custody_rows, colWidths=[1.6 * inch, 5.2 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#1e3a4c")),
                ("TEXTCOLOR", (0, 0), (0, -1), colors.white),
                ("BACKGROUND", (1, 0), (1, -1), colors.HexColor("#f6f1e7")),
                ("FONTNAME", (0, 0), (0, -1), "Times-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c4b8a5")),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(Paragraph("Chain of custody", heading))
    story.append(table)
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph(custody.notes, small))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("Inventory", heading))

    header = ["Name", "Type", "Modified (UTC)", "Owner", "MD5"]
    data: list[list[Any]] = [header]
    for item in result.files:
        data.append(
            [
                Paragraph(html.escape(item.name), small),
                item.file_type,
                item.modified_time_utc or "—",
                Paragraph(html.escape(item.owner_email or "—"), small),
                Paragraph(html.escape(item.md5_checksum or "—"), small),
            ]
        )
    inventory = Table(data, colWidths=[2.0 * inch, 1.1 * inch, 1.6 * inch, 1.6 * inch, 1.5 * inch])
    inventory.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a4c")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#c4b8a5")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f6f1e7")]),
            ]
        )
    )
    story.append(inventory)

    story.append(PageBreak())
    story.append(Paragraph("Revision timeline", heading))
    any_revisions = False
    for item in result.files:
        if not item.revisions:
            continue
        any_revisions = True
        story.append(Paragraph(html.escape(item.name), heading))
        for rev in item.revisions:
            line = (
                f"{rev.modified_time_utc or '—'} · "
                f"{rev.last_modifying_user_email or rev.last_modifying_user_name or '—'} · "
                f"revision {rev.id}"
            )
            if rev.md5_checksum:
                line += f" · MD5 {rev.md5_checksum}"
            story.append(Paragraph(html.escape(line), small))
    if not any_revisions:
        story.append(Paragraph("No revision history was returned for these objects.", body))

    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph("Legal notice", heading))
    story.append(
        Paragraph(
            "This report records metadata supplied by Google Drive at extraction time. "
            "It does not download file contents. Timestamps are expressed in UTC. "
            "Use only with material you are authorized to inspect.",
            body,
        )
    )

    integrity = custody.forensic_integrity_hash_sha256

    def _footer(canvas: Any, doc: Any) -> None:
        canvas.saveState()
        canvas.setFont("Times-Roman", 7)
        canvas.setFillColor(colors.HexColor("#5c564c"))
        canvas.drawCentredString(A4[0] / 2.0, 10 * mm, f"SHA-256 {integrity}")
        canvas.drawCentredString(A4[0] / 2.0, 6 * mm, f"Page {canvas.getPageNumber()}")
        canvas.restoreState()

    document = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=18 * mm,
        title="Forensic metadata report",
        author=custody.examiner,
    )
    document.build(story, onFirstPage=_footer, onLaterPages=_footer)
