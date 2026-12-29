"""Print BB service: read BB folder, extract text PDF with cache, match by So giao nhan."""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from django.utils.translation import gettext as _
from pypdf import PdfReader

from documents.services.po_print import validate_folder_path

SO_GIAO_NHAN_RE = re.compile(r"giao\s*nhan\s*:\s*(\d{10})", re.IGNORECASE)

# In-memory cache keyed by (resolved_path, mtime_ns)
_BB_TEXT_CACHE: dict[tuple[str, int], str] = {}


@dataclass(frozen=True)
class BBDelivery:
    index: int
    sheet: str
    delivery: str
    customer: str
    street: str
    po_raw: str
    shipment: str


@dataclass(frozen=True)
class BBFile:
    path: str
    name: str
    relative_path: str
    delivery: str | None
    error: str = ""
    scanned_no_text: bool = False


@dataclass
class BBRow:
    index: int
    sheet: str
    delivery: str
    customer: str
    street: str
    po_raw: str
    shipment: str
    status: str  # "found" | "missing" | "duplicate" | "unrecognized"
    bb_file: str = ""
    warning: str = ""


@dataclass
class BBReport:
    rows: list[BBRow]
    total_yellow: int = 0
    found_count: int = 0
    missing_count: int = 0
    duplicate_count: int = 0
    unrecognized_count: int = 0


def _extract_bb_text(pdf_path: Path) -> tuple[str, str | None, bool]:
    """Return (text, error, scanned_no_text). Text cached by (path, mtime_ns)."""
    resolved = str(pdf_path.resolve())
    mtime_ns = pdf_path.stat().st_mtime_ns
    cache_key = (resolved, mtime_ns)
    cached = _BB_TEXT_CACHE.get(cache_key)
    if cached is not None:
        return cached

    try:
        reader = PdfReader(resolved)
    except Exception as exc:
        result = "", _("Could not read PDF: %(error)s") % {"error": exc}, False
        _BB_TEXT_CACHE[cache_key] = result
        return result

    parts: list[str] = []
    any_text = False
    for page in reader.pages:
        text = page.extract_text() or ""
        if text:
            any_text = True
            parts.append(text)

    text = "\n".join(parts)
    if not any_text and len(reader.pages) > 0:
        result = "", "", True
    else:
        result = text, None, False

    _BB_TEXT_CACHE[cache_key] = result
    return result


def _delivery_from_bb_text(text: str) -> str | None:
    nfkd = unicodedata.normalize("NFKD", text)
    plain = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    plain = plain.replace("Đ", "D").replace("đ", "d").lower()
    match = SO_GIAO_NHAN_RE.search(plain)
    if not match:
        return None
    return match.group(1)


def scan_bb_folder(raw_path: str) -> list[BBFile]:
    """Scan BB folder (direct level only), read each PDF and extract So giao nhan."""
    root = validate_folder_path(raw_path)
    files: list[BBFile] = []

    for fname in sorted(os.listdir(root)):
        fpath = (root / fname).resolve()
        if not fpath.is_file():
            continue
        if fpath.suffix.lower() != ".pdf":
            continue
        try:
            rel_path = fpath.relative_to(root)
        except ValueError:
            rel_path = Path(fname)

        text, error, scanned_no_text = _extract_bb_text(fpath)
        delivery: str | None = None
        if error:
            delivery = None
        elif scanned_no_text:
            delivery = None
        else:
            delivery = _delivery_from_bb_text(text)

        files.append(
            BBFile(
                path=str(fpath),
                name=fname,
                relative_path=str(rel_path),
                delivery=delivery,
                error=error or "",
                scanned_no_text=scanned_no_text,
            )
        )

    return files


def clear_bb_cache() -> None:
    """Clear in-memory BB PDF text cache (useful for tests)."""
    _BB_TEXT_CACHE.clear()


def match_bb_deliveries(deliveries: list[BBDelivery], bb_files: list[BBFile]) -> BBReport:
    """Match yellow deliveries against BB files by So giao nhan."""
    by_delivery: dict[str, list[BBFile]] = {}
    unrecognized: list[BBFile] = []
    for bf in bb_files:
        if bf.error or bf.scanned_no_text or bf.delivery is None:
            unrecognized.append(bf)
            continue
        by_delivery.setdefault(bf.delivery, []).append(bf)

    rows: list[BBRow] = []
    found_count = 0
    missing_count = 0
    duplicate_count = 0
    unrecognized_count = len(unrecognized)

    for d in deliveries:
        files = by_delivery.get(d.delivery, [])
        if len(files) == 0:
            rows.append(
                BBRow(
                    index=d.index,
                    sheet=d.sheet,
                    delivery=d.delivery,
                    customer=d.customer,
                    street=d.street,
                    po_raw=d.po_raw,
                    shipment=d.shipment,
                    status="missing",
                )
            )
            missing_count += 1
        elif len(files) == 1:
            rows.append(
                BBRow(
                    index=d.index,
                    sheet=d.sheet,
                    delivery=d.delivery,
                    customer=d.customer,
                    street=d.street,
                    po_raw=d.po_raw,
                    shipment=d.shipment,
                    status="found",
                    bb_file=files[0].name,
                )
            )
            found_count += 1
        else:
            file_list = ", ".join(bf.name for bf in files)
            rows.append(
                BBRow(
                    index=d.index,
                    sheet=d.sheet,
                    delivery=d.delivery,
                    customer=d.customer,
                    street=d.street,
                    po_raw=d.po_raw,
                    shipment=d.shipment,
                    status="duplicate",
                    warning=_("Trùng: %(files)s") % {"files": file_list},
                )
            )
            duplicate_count += 1

    for bf in unrecognized:
        rows.append(
            BBRow(
                index=0,
                sheet="",
                delivery=bf.name,
                customer="",
                street="",
                po_raw="",
                shipment="",
                status="unrecognized",
                bb_file=bf.name,
                warning=bf.error or _("PDF khong co so giao nhan"),
            )
        )

    return BBReport(
        rows=rows,
        total_yellow=len(deliveries),
        found_count=found_count,
        missing_count=missing_count,
        duplicate_count=duplicate_count,
        unrecognized_count=unrecognized_count,
    )
