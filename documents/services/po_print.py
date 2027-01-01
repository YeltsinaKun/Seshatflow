"""Print PO service: read colored order Excel, index Vin PDFs, match and merge POs."""

from __future__ import annotations

import io
import os
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from django.utils.translation import gettext as _
from openpyxl import load_workbook
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ContentStream, DecodedStreamObject, DictionaryObject, NameObject

from documents.services.pdf_text import (
    pdf_error_messages,
    read_pdf_page_texts,
    read_pdf_text,
)

VIN_FOLDER_NAMES = frozenset({"win+", "winmart"})
VIN_PREFERRED_HINTS = ("po la", "kho la")
VIN_NAME_ALIASES = ("vinmart", "winmart", "bong sen")
TOTAL_ROW_RE = re.compile(r"^\d+\s+total$", re.IGNORECASE)
VIN_KEY_RE = re.compile(r"(\d{10})$")
DIGIT_GROUP_RE = re.compile(r"\d+")
UNKNOWN_DISTRICT_KEY = "__unknown_district__"
DATE_SEPARATED_RE = re.compile(r"\b\d{1,2}[_\-\.]\d{1,2}[_\-\.]\d{2,4}\b")
YYYYMMDD_RE = re.compile(r"^20\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])$")
HHMMSS_RE = re.compile(r"^(?:[01]\d|2[0-3])[0-5]\d[0-5]\d$")
PAGE_OF_RE = re.compile(r"Trang\s*(\d+)\s*/\s*(\d+)", re.IGNORECASE)
VIN_PO_LABEL_RE = re.compile(r"(?:PO\s*No\.?|Số\s*đơn\s*hàng)[^\d]{0,30}(\d{10})", re.IGNORECASE)
TEN_DIGIT_RE = re.compile(r"\b(\d{10})\b")

# In-memory cache keyed by (resolved_path, mtime_ns)
_VIN_FILE_CACHE: dict[tuple[str, int], VinFileParseResult] = {}


@dataclass(frozen=True)
class OrderDelivery:
    index: int
    sheet: str
    delivery: str
    customer: str
    street: str
    po_raw: str
    shipment: str
    is_vin: bool
    is_mega: bool
    lookup_key: str
    needs_po: bool
    needs_bb: bool
    district: str = ""
    district_key: str = UNKNOWN_DISTRICT_KEY
    district_order: int = 0
    key_error: str = ""


@dataclass(frozen=True)
class CandidateFile:
    path: str
    name: str
    relative_path: str
    cluster_len: int
    page_count: int


@dataclass
class MatchRow:
    index: int
    sheet: str
    delivery: str
    customer: str
    po_raw: str
    shipment: str
    lookup_key: str
    status: str  # "found" | "choose" | "manual" | "pgh"
    street: str = ""
    source_label: str = ""
    file_path: str = ""
    pages: list[int] = field(default_factory=list)
    page_count: int = 0
    reason: str = ""
    warning: str = ""
    candidates: list[CandidateFile] = field(default_factory=list)
    district: str = ""
    district_key: str = UNKNOWN_DISTRICT_KEY
    district_order: int = 0
    needs_po: bool = True


@dataclass
class VinFileParseResult:
    file_path: str
    file_name: str
    scanned_no_text: bool = False
    error: str = ""
    # 1-based page numbers that failed extract_text (kept as empty text).
    error_pages: list[int] = field(default_factory=list)
    # po_number -> {page_num (1-based): expected_total_pages_or_None}
    po_pages: dict[str, dict[int, int | None]] = field(default_factory=dict)


@dataclass
class FolderScanResult:
    root: Path
    vin_pdfs: list[Path] = field(default_factory=list)
    other_pdfs: list[Path] = field(default_factory=list)
    other_files: list[str] = field(default_factory=list)


@dataclass
class PrintPOReport:
    rows: list[MatchRow]
    other_files: list[str] = field(default_factory=list)
    scanned_pdfs: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    read_errors: list[str] = field(default_factory=list)
    total_red: int = 0
    found_count: int = 0
    choose_count: int = 0
    manual_count: int = 0
    pgh_count: int = 0
    total_pages: int = 0
    duplex: bool = True


def _normalize_text(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if not text:
        return ""
    nfkd = unicodedata.normalize("NFKD", text)
    ascii_text = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    ascii_text = ascii_text.replace("Đ", "D").replace("đ", "d")
    return re.sub(r"\s+", " ", ascii_text).strip().lower()


def _is_red_font(cell: Any) -> bool:
    font = getattr(cell, "font", None)
    color = getattr(font, "color", None)
    if color is None or getattr(color, "type", None) != "rgb":
        return False
    rgb = str(color.rgb or "").strip().upper()
    return rgb.endswith("FF0000") and rgb != "000000"


def _is_yellow_fill(cell: Any) -> bool:
    fill = getattr(cell, "fill", None)
    if fill is None:
        return False
    fg = getattr(fill, "fgColor", None)
    if fg is None or getattr(fg, "type", None) != "rgb":
        return False
    rgb = str(fg.rgb or "").strip().upper()
    return rgb.endswith("FFFF00") and rgb != "000000"


def _is_total_row(value: Any) -> bool:
    if value is None:
        return False
    text = str(value).strip()
    return bool(TOTAL_ROW_RE.match(text))


def _is_vin_customer(customer: str) -> bool:
    norm = _normalize_text(customer)
    return any(alias in norm for alias in VIN_NAME_ALIASES)


def _is_mega_customer(customer: str) -> bool:
    norm = _normalize_text(customer)
    return bool(re.search(r"\bmega\b", norm))


def compute_lookup_key(po_raw: str, customer: str) -> tuple[str, bool, bool, str]:
    """Return (lookup_key, is_vin, is_mega, error_reason)."""
    if _is_mega_customer(customer):
        return "", False, True, _("PGH is handled by a separate feature")

    is_vin = _is_vin_customer(customer)
    po_text = str(po_raw or "").strip()
    if not po_text:
        return "", is_vin, False, _("PO cell is blank")

    if is_vin:
        match = VIN_KEY_RE.search(po_text)
        if not match:
            return "", True, False, _("Vin PO does not end with 10 digits")
        return match.group(1), True, False, ""

    groups = [g for g in DIGIT_GROUP_RE.findall(po_text) if len(g) >= 4]
    if not groups:
        return (
            "",
            False,
            False,
            _("Could not find a digit group of at least 4 digits in the PO cell"),
        )
    return groups[-1][-4:], False, False, ""


def _is_aeon_customer(customer: str) -> bool:
    norm = _normalize_text(customer)
    return "aeon" in norm and "cgv" not in norm


def _is_xin_sale_customer(customer: str) -> bool:
    norm = _normalize_text(customer)
    nospace = norm.replace(" ", "")
    return any(
        alias in nospace
        for alias in ("vinmart", "winmart", "bongsen", "jmart", "jmmart", "pizza4p", "sanha")
    )


def _manual_row(d: OrderDelivery, source_label: str) -> MatchRow:
    return MatchRow(
        index=d.index,
        sheet=d.sheet,
        delivery=d.delivery,
        customer=d.customer,
        po_raw=d.po_raw,
        shipment=d.shipment,
        lookup_key=d.lookup_key,
        status="manual",
        source_label=source_label,
        reason="",
    )


def _content_lookup_key(po_raw: str) -> str:
    groups = [g for g in DIGIT_GROUP_RE.findall(po_raw or "") if len(g) >= 4]
    if not groups:
        return ""
    key = groups[-1].lstrip("0")
    return key or groups[-1]


def _text_digit_keys(text: str) -> set[str]:
    keys: set[str] = set()
    for g in DIGIT_GROUP_RE.findall(text or ""):
        if len(g) >= 4:
            k = g.lstrip("0") or g
            keys.add(k)
    return keys


def _match_po_in_pdf(po_raw: str, pdf_path: Path) -> tuple[bool, list[int]]:
    key = _content_lookup_key(po_raw)
    if not key:
        return False, []
    text, error_pages = read_pdf_text(pdf_path)
    if not text:
        return False, error_pages
    return key in _text_digit_keys(text), error_pages


def _matching_pages_in_pdf(po_raw: str, pdf_path: Path) -> tuple[list[int], list[int]]:
    """Trả về (danh sách trang 1-based chứa khóa PO, danh sách trang lỗi đọc)."""
    key = _content_lookup_key(po_raw)
    if not key:
        return [], []
    page_texts, error_pages = read_pdf_page_texts(pdf_path)
    pages: list[int] = []
    for idx, text in enumerate(page_texts, start=1):
        if key in _text_digit_keys(text):
            pages.append(idx)
    return pages, error_pages


def _candidate_from_path(pdf_path: Path, root: Path) -> CandidateFile:
    try:
        rel_path = str(pdf_path.relative_to(root))
    except ValueError:
        rel_path = pdf_path.name
    try:
        page_count = len(PdfReader(str(pdf_path)).pages)
    except Exception:
        page_count = 0
    return CandidateFile(
        path=str(pdf_path),
        name=pdf_path.name,
        relative_path=rel_path,
        cluster_len=0,
        page_count=page_count,
    )


def _found_row(
    d: OrderDelivery,
    c: CandidateFile,
    pages: list[int] | None = None,
    warning: str = "",
) -> MatchRow:
    return MatchRow(
        index=d.index,
        sheet=d.sheet,
        delivery=d.delivery,
        customer=d.customer,
        po_raw=d.po_raw,
        shipment=d.shipment,
        lookup_key=d.lookup_key,
        status="found",
        source_label=c.name,
        file_path=c.path,
        pages=pages if pages is not None else list(range(1, c.page_count + 1)),
        page_count=len(pages) if pages is not None else c.page_count,
        warning=warning,
    )


def _resolve_headers(ws: Any) -> dict[str, int]:
    headers: dict[str, int] = {}
    for col_idx in range(1, ws.max_column + 1):
        val = ws.cell(row=1, column=col_idx).value
        norm = _normalize_text(val)
        if norm in ("delivery", "ma delivery", "so delivery"):
            headers["delivery"] = col_idx
        elif norm in ("name ship", "nameship", "customer", "khach hang", "ten khach"):
            headers["name_ship"] = col_idx
        elif norm in ("po", "so po", "po no"):
            headers["po"] = col_idx
        elif norm in ("shipment", "chuyen", "so chuyen"):
            headers["shipment"] = col_idx
        elif norm in ("street", "dia chi", "địa chỉ"):
            headers["street"] = col_idx
        elif norm in ("district", "quan"):
            headers["district"] = col_idx
    return headers


def _district_identity(value: Any) -> tuple[str, str]:
    label = re.sub(r"\s+", " ", str(value or "")).strip()
    if not label:
        return "", UNKNOWN_DISTRICT_KEY
    return label.upper(), label.casefold()


def read_colored_deliveries(file_obj: Any) -> list[OrderDelivery]:
    """Read red/yellow Deliveries from every visible sheet with a Delivery column.

    Red font => needs PO. Yellow fill => needs BB. Raises ValueError if no visible sheet has a
    Delivery column, or if no colored Delivery cell exists.
    """
    wb = load_workbook(file_obj, data_only=True)
    seen_deliveries: set[str] = set()
    deliveries: list[OrderDelivery] = []
    sheets_with_delivery = False
    district_labels: dict[str, str] = {}
    district_order: dict[str, int] = {}

    try:
        for ws in wb.worksheets:
            if ws.sheet_state != "visible":
                continue
            headers = _resolve_headers(ws)
            deliv_col = headers.get("delivery")
            if not deliv_col:
                continue
            sheets_with_delivery = True
            name_col = headers.get("name_ship")
            street_col = headers.get("street")
            po_col = headers.get("po")
            ship_col = headers.get("shipment")
            district_col = headers.get("district")

            for row_idx in range(2, ws.max_row + 1):
                deliv_cell = ws.cell(row=row_idx, column=deliv_col)
                raw_deliv = deliv_cell.value
                if raw_deliv is None:
                    continue
                if _is_total_row(raw_deliv):
                    continue

                raw_district = (
                    ws.cell(row=row_idx, column=district_col).value if district_col else ""
                )
                district, district_key = _district_identity(raw_district)
                if district_key not in district_order:
                    district_order[district_key] = len(district_order)
                    district_labels[district_key] = district

                is_red = _is_red_font(deliv_cell)
                is_yellow = _is_yellow_fill(deliv_cell)
                if not (is_red or is_yellow):
                    continue

                deliv_str = str(raw_deliv).strip()
                if not deliv_str:
                    continue
                if deliv_str in seen_deliveries:
                    continue
                seen_deliveries.add(deliv_str)

                needs_po = is_red
                needs_bb = is_yellow
                customer = (
                    str(ws.cell(row=row_idx, column=name_col).value or "").strip()
                    if name_col
                    else ""
                )
                street = (
                    str(ws.cell(row=row_idx, column=street_col).value or "").strip()
                    if street_col
                    else ""
                )
                po_raw = (
                    str(ws.cell(row=row_idx, column=po_col).value or "").strip() if po_col else ""
                )
                shipment = (
                    str(ws.cell(row=row_idx, column=ship_col).value or "").strip()
                    if ship_col
                    else ""
                )
                key, is_vin, is_mega, key_error = compute_lookup_key(po_raw, customer)

                deliveries.append(
                    OrderDelivery(
                        index=len(deliveries) + 1,
                        sheet=ws.title.strip(),
                        delivery=deliv_str,
                        customer=customer,
                        street=street,
                        po_raw=po_raw,
                        shipment=shipment,
                        is_vin=is_vin,
                        is_mega=is_mega,
                        lookup_key=key,
                        needs_po=needs_po,
                        needs_bb=needs_bb,
                        district=district_labels[district_key],
                        district_key=district_key,
                        district_order=district_order[district_key],
                        key_error=key_error,
                    )
                )
    finally:
        wb.close()

    if not sheets_with_delivery:
        raise ValueError(_("Không tìm thấy cột Delivery"))

    if not deliveries:
        raise ValueError(_("File chưa tô màu"))

    return deliveries


def validate_folder_path(raw_path: str) -> Path:
    """Validate and resolve a user-provided folder path, rejecting path traversal."""
    cleaned = str(raw_path or "").strip()
    if not cleaned:
        raise ValueError(_("Enter the PO folder path."))
    if ".." in Path(cleaned.replace("\\", "/")).parts:
        raise ValueError(_("The folder path is invalid (it cannot contain '..')."))
    resolved = Path(cleaned).resolve()
    if not resolved.exists():
        raise ValueError(_("Folder not found: %(path)s") % {"path": cleaned})
    if not resolved.is_dir():
        raise ValueError(_("Path is not a folder: %(path)s") % {"path": cleaned})
    return resolved


def scan_po_folder(raw_path: str) -> FolderScanResult:
    """Recursively scan PO folder without modifying anything."""
    root = validate_folder_path(raw_path)
    result = FolderScanResult(root=root)

    for dirpath, _dirnames, filenames in os.walk(root, followlinks=False):
        current_dir = Path(dirpath).resolve()
        try:
            current_dir.relative_to(root)
        except ValueError:
            continue

        rel_parts_lower = {p.lower() for p in current_dir.relative_to(root).parts}
        in_vin_dir = bool(rel_parts_lower & VIN_FOLDER_NAMES)

        for fname in sorted(filenames):
            fpath = (current_dir / fname).resolve()
            try:
                rel_path = fpath.relative_to(root)
            except ValueError:
                continue

            suffix = fpath.suffix.lower()
            if suffix == ".pdf":
                if in_vin_dir:
                    result.vin_pdfs.append(fpath)
                else:
                    result.other_pdfs.append(fpath)
            else:
                result.other_files.append(str(rel_path))

    result.vin_pdfs.sort()
    result.other_pdfs.sort()
    return result


def _parse_vin_pdf(pdf_path: Path) -> VinFileParseResult:
    resolved = str(pdf_path.resolve())
    mtime_ns = pdf_path.stat().st_mtime_ns
    cache_key = (resolved, mtime_ns)
    cached = _VIN_FILE_CACHE.get(cache_key)
    if cached is not None:
        return cached

    parsed = VinFileParseResult(file_path=resolved, file_name=pdf_path.name)
    try:
        reader = PdfReader(resolved)
    except Exception as exc:
        parsed.error = _("Could not read PDF: %(error)s") % {"error": exc}
        _VIN_FILE_CACHE[cache_key] = parsed
        return parsed

    any_text = False
    for page_idx, page in enumerate(reader.pages, start=1):
        try:
            text = (page.extract_text() or "").strip()
        except Exception:
            text = ""
            parsed.error_pages.append(page_idx)
        if text:
            any_text = True

        total_pages: int | None = None
        page_match = PAGE_OF_RE.search(text)
        if page_match:
            total_pages = int(page_match.group(2))

        po_numbers: set[str] = set()
        for m in VIN_PO_LABEL_RE.finditer(text):
            po_numbers.add(m.group(1))
        if not po_numbers:
            for m in TEN_DIGIT_RE.finditer(text):
                po_numbers.add(m.group(1))

        for po_num in po_numbers:
            pages_map = parsed.po_pages.setdefault(po_num, {})
            # Store actual 1-based PDF page index mapped to logical (page_num, total_pages)
            # We track by PDF page index to avoid collisions when extracting.
            pages_map[page_idx] = (
                total_pages if total_pages is not None else pages_map.get(page_idx)
            )
            # Track by PDF page index so multi-PO files extract exact pages.

    if not any_text and len(reader.pages) > 0:
        parsed.scanned_no_text = True
        parsed.error = _("PDF has no text (scanned image; OCR is not supported)")

    _VIN_FILE_CACHE[cache_key] = parsed
    return parsed


def build_vin_index(
    vin_pdfs: list[Path],
) -> tuple[dict[str, list[tuple[VinFileParseResult, list[int], int | None]]], list[str]]:
    """Build mapping po_number -> list[(parsed_file, 1-based pages, expected_total)]."""
    index: dict[str, list[tuple[VinFileParseResult, list[int], int | None]]] = {}
    scanned_pdfs: list[str] = []

    vin_read_errors: list[str] = []

    for pdf_path in vin_pdfs:
        parsed = _parse_vin_pdf(pdf_path)
        if parsed.scanned_no_text:
            scanned_pdfs.append(parsed.file_name)
            continue
        if parsed.error:
            continue
        if parsed.error_pages:
            vin_read_errors.extend(pdf_error_messages(parsed.file_name, parsed.error_pages))

        for po_num, page_map in parsed.po_pages.items():
            pdf_pages = sorted(page_map.keys())
            expected_totals = [t for t in page_map.values() if t is not None]
            expected_total = max(expected_totals) if expected_totals else None
            index.setdefault(po_num, []).append((parsed, pdf_pages, expected_total))

    return index, scanned_pdfs, vin_read_errors


def _is_vin_preferred(file_name: str) -> bool:
    norm = _normalize_text(file_name)
    return any(hint in norm for hint in VIN_PREFERRED_HINTS)


def extract_filename_digit_candidates(filename: str) -> list[str]:
    """Extract digit clusters from a PDF filename, excluding date/time clusters."""
    stem = Path(filename).stem
    # Remove separated dates like 19_12_2026 or 19-12-2026
    cleaned = DATE_SEPARATED_RE.sub(" ", stem)
    raw_groups = DIGIT_GROUP_RE.findall(cleaned)

    candidates: list[str] = []
    saw_yyyymmdd = False
    for group in raw_groups:
        if YYYYMMDD_RE.match(group):
            saw_yyyymmdd = True
            continue
        if saw_yyyymmdd and HHMMSS_RE.match(group):
            continue
        candidates.append(group)
    return candidates


def match_other_pdf_by_key(key: str, other_pdfs: list[Path], root: Path) -> list[CandidateFile]:
    """Match PDFs whose filename has a digit cluster ending with `key` (excluding date/time)."""
    if not key:
        return []
    matches: list[CandidateFile] = []
    for pdf_path in other_pdfs:
        clusters = extract_filename_digit_candidates(pdf_path.name)
        matching_clusters = [c for c in clusters if len(c) >= 4 and c.endswith(key)]
        if not matching_clusters:
            continue
        best_len = max(len(c) for c in matching_clusters)
        try:
            rel_path = str(pdf_path.relative_to(root))
        except ValueError:
            rel_path = pdf_path.name
        try:
            page_count = len(PdfReader(str(pdf_path)).pages)
        except Exception:
            page_count = 0
        matches.append(
            CandidateFile(
                path=str(pdf_path),
                name=pdf_path.name,
                relative_path=rel_path,
                cluster_len=best_len,
                page_count=page_count,
            )
        )
    return matches


def match_po_deliveries(
    deliveries: list[OrderDelivery],
    scan: FolderScanResult,
    duplex: bool = True,
    selected_choices: dict[str, str] | None = None,
) -> PrintPOReport:
    """Match all red Deliveries against scanned PO folder."""
    selected = selected_choices or {}
    read_errors: list[str] = []
    vin_index, scanned_pdfs, vin_read_errors = build_vin_index(scan.vin_pdfs)
    read_errors.extend(vin_read_errors)

    rows: list[MatchRow] = []
    for d in deliveries:
        if d.is_mega:
            rows.append(
                MatchRow(
                    index=d.index,
                    sheet=d.sheet,
                    delivery=d.delivery,
                    customer=d.customer,
                    po_raw=d.po_raw,
                    shipment=d.shipment,
                    lookup_key="",
                    status="pgh",
                    source_label="PGH",
                    reason=d.key_error or _("PGH is handled by a separate feature"),
                )
            )
            continue

        if d.needs_bb and not d.needs_po:
            rows.append(
                MatchRow(
                    index=d.index,
                    sheet=d.sheet,
                    delivery=d.delivery,
                    customer=d.customer,
                    po_raw=d.po_raw,
                    shipment=d.shipment,
                    lookup_key="",
                    status="bb_only",
                    source_label="—",
                    reason="",
                )
            )
            continue

        if d.key_error or not d.lookup_key:
            rows.append(
                _manual_row(
                    d,
                    _("Xin sale") if _is_xin_sale_customer(d.customer) else _("Xử lý tay"),
                )
            )
            continue

        if d.is_vin:
            entries = vin_index.get(d.lookup_key, [])
            if not entries:
                rows.append(_manual_row(d, _("Xin sale")))
                continue

            warning = ""
            chosen_entry = entries[0]
            if len(entries) > 1:
                preferred = [e for e in entries if _is_vin_preferred(e[0].file_name)]
                chosen_entry = preferred[0] if preferred else entries[0]
                file_list = ", ".join(e[0].file_name for e in entries)
                warning = _(
                    "PO appears in multiple files (%(files)s); %(chosen)s was prioritized."
                ) % {"files": file_list, "chosen": chosen_entry[0].file_name}

            parsed_file, pages, expected_total = chosen_entry
            if expected_total is not None and len(pages) < expected_total:
                rows.append(
                    MatchRow(
                        index=d.index,
                        sheet=d.sheet,
                        delivery=d.delivery,
                        customer=d.customer,
                        po_raw=d.po_raw,
                        shipment=d.shipment,
                        lookup_key=d.lookup_key,
                        status="manual",
                        source_label=_("%(file)s, page(s) %(pages)s")
                        % {"file": parsed_file.file_name, "pages": ", ".join(map(str, pages))},
                        file_path=parsed_file.file_path,
                        pages=pages,
                        page_count=len(pages),
                        reason=_("Missing Vin PO pages (found %(found)s of %(expected)s)")
                        % {"found": len(pages), "expected": expected_total},
                        warning=warning,
                    )
                )
                continue

            rows.append(
                MatchRow(
                    index=d.index,
                    sheet=d.sheet,
                    delivery=d.delivery,
                    customer=d.customer,
                    po_raw=d.po_raw,
                    shipment=d.shipment,
                    lookup_key=d.lookup_key,
                    status="found",
                    source_label=_("%(file)s, page(s) %(pages)s")
                    % {"file": parsed_file.file_name, "pages": ", ".join(map(str, pages))},
                    file_path=parsed_file.file_path,
                    pages=pages,
                    page_count=len(pages),
                    warning=warning,
                )
            )
            continue

        # Non-Vin customers
        if _is_aeon_customer(d.customer):
            # AEON: dò nội dung từng trang, không dựa vào tên file
            matching_files: list[tuple[Path, list[int]]] = []
            for pdf_path in scan.other_pdfs:
                pages, err_pages = _matching_pages_in_pdf(d.po_raw, pdf_path)
                if err_pages:
                    read_errors.extend(pdf_error_messages(pdf_path.name, err_pages))
                if pages:
                    matching_files.append((pdf_path, pages))
            if not matching_files:
                rows.append(
                    _manual_row(
                        d,
                        _("Xin sale") if _is_xin_sale_customer(d.customer) else _("Xử lý tay"),
                    )
                )
                continue
            chosen_path = selected.get(d.delivery)
            if chosen_path:
                chosen_matching = [(p, pg) for p, pg in matching_files if str(p) == chosen_path]
                if chosen_matching:
                    pdf_path, pages = chosen_matching[0]
                    c = _candidate_from_path(pdf_path, scan.root)
                    rows.append(_found_row(d, c, pages=pages))
                    continue
            if len(matching_files) == 1:
                pdf_path, pages = matching_files[0]
                c = _candidate_from_path(pdf_path, scan.root)
                try:
                    total_pages_pdf = len(PdfReader(str(pdf_path)).pages)
                except Exception:
                    total_pages_pdf = len(pages)
                warning = ""
                if len(pages) < total_pages_pdf:
                    warning = _("Chỉ lấy %(matched)s của %(total)s trang") % {
                        "matched": len(pages),
                        "total": total_pages_pdf,
                    }
                rows.append(_found_row(d, c, pages=pages, warning=warning))
                continue
            # Nhiều file cùng khớp nội dung: Cần chọn
            candidates = [
                _candidate_from_path(pdf_path, scan.root) for pdf_path, _ in matching_files
            ]
            rows.append(
                MatchRow(
                    index=d.index,
                    sheet=d.sheet,
                    delivery=d.delivery,
                    customer=d.customer,
                    po_raw=d.po_raw,
                    shipment=d.shipment,
                    lookup_key=d.lookup_key,
                    status="choose",
                    reason=_("Found %(count)s candidate files; choose one")
                    % {"count": len(candidates)},
                    candidates=candidates,
                )
            )
            continue

        candidates = match_other_pdf_by_key(d.lookup_key, scan.other_pdfs, scan.root)

        # Check explicit user choice if provided
        chosen_path = selected.get(d.delivery)
        if chosen_path:
            matching_choice = [c for c in candidates if c.path == chosen_path]
            if matching_choice and matching_choice[0].page_count > 0:
                c = matching_choice[0]
                rows.append(
                    MatchRow(
                        index=d.index,
                        sheet=d.sheet,
                        delivery=d.delivery,
                        customer=d.customer,
                        po_raw=d.po_raw,
                        shipment=d.shipment,
                        lookup_key=d.lookup_key,
                        status="found",
                        source_label=c.name,
                        file_path=c.path,
                        pages=list(range(1, c.page_count + 1)),
                        page_count=c.page_count,
                        candidates=candidates,
                    )
                )
                continue

        if len(candidates) == 0:
            # Fallback: dò nội dung từng trang
            matching_files = []
            for pdf_path in scan.other_pdfs:
                pages, err_pages = _matching_pages_in_pdf(d.po_raw, pdf_path)
                if err_pages:
                    read_errors.extend(pdf_error_messages(pdf_path.name, err_pages))
                if pages:
                    matching_files.append((pdf_path, pages))
            if not matching_files:
                rows.append(
                    _manual_row(
                        d,
                        _("Xin sale") if _is_xin_sale_customer(d.customer) else _("Xử lý tay"),
                    )
                )
                continue
            chosen_path = selected.get(d.delivery)
            if chosen_path:
                chosen_matching = [(p, pg) for p, pg in matching_files if str(p) == chosen_path]
                if chosen_matching:
                    pdf_path, pages = chosen_matching[0]
                    c = _candidate_from_path(pdf_path, scan.root)
                    rows.append(_found_row(d, c, pages=pages))
                    continue
            if len(matching_files) == 1:
                pdf_path, pages = matching_files[0]
                c = _candidate_from_path(pdf_path, scan.root)
                try:
                    total_pages_pdf = len(PdfReader(str(pdf_path)).pages)
                except Exception:
                    total_pages_pdf = len(pages)
                warning = ""
                if len(pages) < total_pages_pdf:
                    warning = _("Chỉ lấy %(matched)s của %(total)s trang") % {
                        "matched": len(pages),
                        "total": total_pages_pdf,
                    }
                rows.append(_found_row(d, c, pages=pages, warning=warning))
                continue
            candidates = [
                _candidate_from_path(pdf_path, scan.root) for pdf_path, _ in matching_files
            ]
            rows.append(
                MatchRow(
                    index=d.index,
                    sheet=d.sheet,
                    delivery=d.delivery,
                    customer=d.customer,
                    po_raw=d.po_raw,
                    shipment=d.shipment,
                    lookup_key=d.lookup_key,
                    status="choose",
                    reason=_("Found %(count)s candidate files; choose one")
                    % {"count": len(candidates)},
                    candidates=candidates,
                )
            )
            continue

        if len(candidates) == 1 and candidates[0].page_count > 0:
            c = candidates[0]
            rows.append(_found_row(d, c))
        elif len(candidates) == 1:
            rows.append(
                MatchRow(
                    index=d.index,
                    sheet=d.sheet,
                    delivery=d.delivery,
                    customer=d.customer,
                    po_raw=d.po_raw,
                    shipment=d.shipment,
                    lookup_key=d.lookup_key,
                    status="manual",
                    source_label=_("Xử lý tay"),
                    reason=_("Could not read PDF: %(error)s") % {"error": candidates[0].name},
                )
            )
        else:
            rows.append(
                MatchRow(
                    index=d.index,
                    sheet=d.sheet,
                    delivery=d.delivery,
                    customer=d.customer,
                    po_raw=d.po_raw,
                    shipment=d.shipment,
                    lookup_key=d.lookup_key,
                    status="choose",
                    reason=_("Found %(count)s candidate files; choose one")
                    % {"count": len(candidates)},
                    candidates=candidates,
                )
            )

    delivery_by_id = {d.delivery: d for d in deliveries}
    for row in rows:
        delivery = delivery_by_id[row.delivery]
        row.district = delivery.district
        row.district_key = delivery.district_key
        row.district_order = delivery.district_order
        row.needs_po = delivery.needs_po

    return PrintPOReport(
        rows=rows,
        other_files=scan.other_files,
        scanned_pdfs=scanned_pdfs,
        total_red=sum(row.needs_po for row in rows),
        found_count=sum(1 for r in rows if r.status == "found"),
        choose_count=sum(1 for r in rows if r.status == "choose"),
        manual_count=sum(1 for r in rows if r.status == "manual"),
        pgh_count=sum(1 for r in rows if r.status == "pgh"),
        total_pages=po_page_count(rows, duplex=duplex),
        duplex=duplex,
        read_errors=read_errors,
    )


def order_po_rows(
    rows: list[MatchRow],
    delivery_ids: list[str] | None = None,
    order_mode: str = "file",
) -> list[MatchRow]:
    """Filter by Delivery IDs and order rows for the requested PDF sequence."""
    selected_ids = None if delivery_ids is None else set(delivery_ids)
    filtered = [row for row in rows if selected_ids is None or row.delivery in selected_ids]
    if order_mode == "district":
        return sorted(
            filtered,
            key=lambda row: (
                row.district_key == UNKNOWN_DISTRICT_KEY,
                row.district_order,
                row.index,
            ),
        )
    return sorted(filtered, key=lambda row: row.index)


def po_page_count(
    rows: list[MatchRow],
    *,
    duplex: bool = True,
    include_missing_placeholder: bool = False,
    insert_district_separators: bool = False,
) -> int:
    page_count = 0
    districts_with_pages: set[str] = set()
    for row in rows:
        if row.status == "found" and row.page_count > 0:
            page_count += row.page_count
            if duplex and row.page_count % 2 == 1:
                page_count += 1
            if insert_district_separators:
                districts_with_pages.add(row.district_key)
        elif include_missing_placeholder and row.status == "manual" and row.needs_po:
            page_count += 1 + int(duplex)
            if insert_district_separators:
                districts_with_pages.add(row.district_key)

    if insert_district_separators:
        page_count += len(districts_with_pages) * (1 + int(duplex))
    return page_count


def _add_placeholder_page(writer: PdfWriter, delivery: str) -> None:
    page = writer.add_blank_page(width=595, height=842)
    safe_text = _normalize_text(f"THIEU PO - {delivery}").upper()
    safe_text = safe_text.replace("(", "").replace(")", "").replace("\\", "")
    font_dict = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    font_ref = writer._add_object(font_dict)
    resources = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font_ref})}
    )
    page[NameObject("/Resources")] = resources
    stream = DecodedStreamObject()
    stream.set_data(
        f"BT /F1 18 Tf 72 720 Td ({safe_text}) Tj ET".encode("latin-1", errors="replace")
    )
    page[NameObject("/Contents")] = writer._add_object(ContentStream(stream, writer))


def _add_district_separator_page(writer: PdfWriter, district: str, delivery_count: int) -> None:
    page = writer.add_blank_page(width=595, height=842)
    label = district or _("Unclear district")
    text = _normalize_text(f"{label} - {delivery_count} {_('Delivery')}").upper()
    text = text.replace("(", "").replace(")", "").replace("\\", "")
    font_dict = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    font_ref = writer._add_object(font_dict)
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font_ref})}
    )
    stream = DecodedStreamObject()
    stream.set_data(f"BT /F1 18 Tf 72 720 Td ({text}) Tj ET".encode("latin-1", errors="replace"))
    page[NameObject("/Contents")] = writer._add_object(ContentStream(stream, writer))


def merge_po_pdf(
    rows: list[MatchRow],
    duplex: bool = True,
    include_missing_placeholder: bool = False,
    insert_district_separators: bool = False,
) -> tuple[bytes, int]:
    """Merge matched PO pages in order. Inserts a blank page after odd-page POs when duplex=True."""
    writer = PdfWriter()
    reader_cache: dict[str, PdfReader] = {}
    district_counts: dict[str, int] = {}
    district_names: dict[str, str] = {}
    districts_with_pages: set[str] = set()
    if insert_district_separators:
        for row in rows:
            if row.status == "found" and row.page_count > 0:
                district_counts[row.district_key] = district_counts.get(row.district_key, 0) + 1
                district_names.setdefault(row.district_key, row.district)
                districts_with_pages.add(row.district_key)
            elif include_missing_placeholder and row.status == "manual" and row.needs_po:
                district_names.setdefault(row.district_key, row.district)
                districts_with_pages.add(row.district_key)
    printed_districts: set[str] = set()

    for row in rows:
        has_po_pages = row.status == "found" and row.file_path and row.pages
        has_placeholder = include_missing_placeholder and row.status == "manual" and row.needs_po
        if (
            insert_district_separators
            and row.district_key not in printed_districts
            and row.district_key in districts_with_pages
            and (has_po_pages or has_placeholder)
        ):
            _add_district_separator_page(
                writer,
                district_names[row.district_key],
                district_counts.get(row.district_key, 0),
            )
            if duplex:
                writer.add_blank_page(width=595, height=842)
            printed_districts.add(row.district_key)

        if has_po_pages:
            reader = reader_cache.get(row.file_path)
            if reader is None:
                try:
                    reader = PdfReader(row.file_path)
                except Exception:
                    reader_cache[row.file_path] = None
                    reader = None
                else:
                    reader_cache[row.file_path] = reader

            if reader is None:
                continue

            added = 0
            last_page = None
            for page_num in row.pages:
                idx = page_num - 1
                if 0 <= idx < len(reader.pages):
                    last_page = reader.pages[idx]
                    writer.add_page(last_page)
                    added += 1

            if duplex and added % 2 == 1 and last_page is not None:
                box = last_page.mediabox
                writer.add_blank_page(width=float(box.width), height=float(box.height))
        elif has_placeholder:
            _add_placeholder_page(writer, row.delivery)
            if duplex:
                writer.add_blank_page(width=595, height=842)

    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue(), len(writer.pages)


def clear_vin_cache() -> None:
    """Clear in-memory Vin PDF parse cache (useful for tests)."""
    _VIN_FILE_CACHE.clear()


def yellow_deliveries(deliveries: list[OrderDelivery]) -> list[OrderDelivery]:
    """Return BB-needed deliveries (needs_bb) in order."""
    return [d for d in deliveries if d.needs_bb]
