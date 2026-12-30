"""Print BB service: read BB folder, extract text PDF with shared cache, match by So giao nhan."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from django.utils.translation import gettext as _

from documents.services.pdf_text import (
    _build_file_error,
    delivery_from_bb_text,
    read_pdf_text,
)
from documents.services.po_print import validate_folder_path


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
    bb_error: str = ""
    read_errors: list[str] = field(default_factory=list)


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

        text, error_pages = read_pdf_text(fpath)
        if error_pages:
            delivery = None
            scanned_no_text = False
            error = _build_file_error(fname, error_pages)
        elif text == "":
            delivery = None
            scanned_no_text = False
            error = ""
        else:
            delivery = delivery_from_bb_text(text)
            scanned_no_text = delivery is None
            error = ""

        files.append(
            BBFile(
                path=str(fpath),
                name=fname,
                relative_path=str(rel_path),
                delivery=delivery,
                error=error,
                scanned_no_text=scanned_no_text,
            )
        )

    return files


def clear_bb_cache() -> None:
    """Clear shared PDF text cache (useful for tests)."""
    from documents.services.pdf_text import clear_pdf_text_cache

    clear_pdf_text_cache()


def match_bb_deliveries(deliveries: list[BBDelivery], bb_files: list[BBFile]) -> BBReport:
    """Match yellow deliveries against BB files by So giao nhan."""
    by_delivery: dict[str, list[BBFile]] = {}
    unrecognized: list[BBFile] = []
    read_errors: list[str] = []
    for bf in bb_files:
        if bf.error:
            read_errors.append(bf.error)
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
        read_errors=read_errors,
    )
