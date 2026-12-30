"""Views for the Print Documents page (HTMX + PDF download)."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods

from documents.services.bb_print import BBDelivery, match_bb_deliveries, scan_bb_folder
from documents.services.po_print import (
    MatchRow,
    PrintPOReport,
    match_po_deliveries,
    merge_po_pdf,
    read_colored_deliveries,
    scan_po_folder,
)

MAX_EXCEL_UPLOAD_BYTES = 20 * 1024 * 1024  # 20 MB
SESSION_EXCEL_KEY = "print_po_excel_path"
SESSION_EXCEL_NAME_KEY = "print_po_excel_name"
SESSION_FOLDER_KEY = "print_po_folder_path"
SESSION_BB_FOLDER_KEY = "print_po_bb_folder_path"
SESSION_BB_ENABLED_KEY = "print_po_bb_enabled"
SESSION_DUPLEX_KEY = "print_po_duplex"
SESSION_PLACEHOLDER_KEY = "print_po_placeholder"
DATE_IN_NAME_RE = re.compile(r"(\d{2}[.\-_]\d{2})")
EINVOICE_URL_TEMPLATE = "https://einvoice.coca-cola.com.vn/tra-cuu-hoa-don/#delivery={}"


def _save_temp_excel(uploaded_file) -> str:
    fd, tmp_path = tempfile.mkstemp(prefix="docshub_print_po_", suffix=".xlsx")
    try:
        with os.fdopen(fd, "wb") as handle:
            for chunk in uploaded_file.chunks():
                handle.write(chunk)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise
    return tmp_path


def _extract_selected_choices(post_data) -> dict[str, str]:
    choices: dict[str, str] = {}
    for key, val in post_data.items():
        if key.startswith("choice_") and val:
            delivery = key[len("choice_") :]
            choices[delivery] = str(val).strip()
    return choices


def _output_filename(excel_name: str) -> str:
    match = DATE_IN_NAME_RE.search(excel_name or "")
    if match:
        date_part = match.group(1).replace("-", ".").replace("_", ".")
        return f"PO_{date_part}.pdf"
    return f"PO_{datetime.now().strftime('%d.%m')}.pdf"


def _deliveries_to_bb(deliveries):
    """Map BB-needed OrderDeliveries (needs_bb) to BBDeliveries preserving order."""
    bb: list[BBDelivery] = []
    for d in deliveries:
        if not d.needs_bb:
            continue
        bb.append(
            BBDelivery(
                index=d.index,
                sheet=d.sheet,
                delivery=d.delivery,
                customer=d.customer,
                street=d.street,
                po_raw=d.po_raw,
                shipment=d.shipment,
            )
        )
    return bb


def _pending_match_rows(deliveries):
    """Build pending MatchRow rows from deliveries (no folder lookup yet)."""
    rows: list[MatchRow] = []
    for d in deliveries:
        rows.append(
            MatchRow(
                index=d.index,
                sheet=d.sheet,
                delivery=d.delivery,
                customer=d.customer,
                street=d.street,
                po_raw=d.po_raw,
                shipment=d.shipment,
                lookup_key=d.lookup_key,
                status="pending",
                source_label="",
            )
        )
    return rows


def _pending_report(deliveries, read_errors=None):
    return PrintPOReport(
        rows=_pending_match_rows(deliveries),
        read_errors=list(read_errors or []),
    )


def _build_reports_from_inputs(
    excel_path: str,
    folder_path: str,
    bb_folder_path: str,
    bb_enabled: bool,
    duplex: bool,
    selected_choices: dict[str, str] | None = None,
):
    """Build PO and BB reports from inputs.

    The Excel file is always read so the delivery list can be shown even when no
    PO/BB folder is provided. Folder lookup is optional: a missing folder leaves
    PO/BB columns empty; an invalid folder keeps the list and reports the error
    above it.
    Returns (report_po, report_bb, error). error is only set for Excel problems.
    """
    if not excel_path or not os.path.isfile(excel_path):
        return None, None, _("The uploaded order file was not found. Please select it again.")
    try:
        deliveries = read_colored_deliveries(excel_path)
    except Exception as exc:
        return None, None, _("Could not read the Excel file: %(error)s") % {"error": exc}

    read_errors: list[str] = []

    # PO lookup (only when a PO folder is provided)
    report_po = _pending_report(deliveries)
    if folder_path.strip():
        try:
            scan = scan_po_folder(folder_path)
        except ValueError as exc:
            scan = None
            read_errors.append(str(exc))
        if scan is not None:
            report_po = match_po_deliveries(
                deliveries=deliveries,
                scan=scan,
                duplex=duplex,
                selected_choices=selected_choices,
            )
            read_errors.extend(report_po.read_errors or [])
    street_by_delivery = {d.delivery: d.street for d in deliveries}
    for row in report_po.rows:
        row.street = street_by_delivery.get(row.delivery, "")

    # BB lookup (only when BB toggle is on and a BB folder is provided)
    report_bb = None
    if bb_enabled and bb_folder_path.strip():
        try:
            bb_files = scan_bb_folder(bb_folder_path)
        except ValueError as exc:
            bb_files = []
            read_errors.append(str(exc))
        bb_deliveries = _deliveries_to_bb(deliveries)
        report_bb = match_bb_deliveries(bb_deliveries, bb_files)
        read_errors.extend(report_bb.read_errors or [])

    return report_po, report_bb, None


@login_required
@require_http_methods(["GET", "POST"])
def print_po(request: HttpRequest) -> HttpResponse:
    context: dict = {
        "excel_name": request.session.get(SESSION_EXCEL_NAME_KEY, ""),
        "folder_path": request.session.get(SESSION_FOLDER_KEY, ""),
        "bb_folder_path": request.session.get(SESSION_BB_FOLDER_KEY, ""),
        "bb_enabled": request.session.get(SESSION_BB_ENABLED_KEY, False),
        "duplex": request.session.get(SESSION_DUPLEX_KEY, True),
        "include_placeholder": request.session.get(SESSION_PLACEHOLDER_KEY, False),
        "report_po": None,
        "report_bb": None,
        "error": None,
    }

    if request.method == "POST":
        folder_path = request.POST.get("folder_path", "").strip()
        bb_folder_path = request.POST.get("bb_folder_path", "").strip()
        bb_enabled = request.POST.get("bb_enabled") == "on"
        duplex = request.POST.get("duplex") == "on"
        include_placeholder = request.POST.get("include_placeholder") == "on"
        selected_choices = _extract_selected_choices(request.POST)

        context["folder_path"] = folder_path
        context["bb_folder_path"] = bb_folder_path
        context["bb_enabled"] = bb_enabled
        context["duplex"] = duplex
        context["include_placeholder"] = include_placeholder

        uploaded = request.FILES.get("order_file")
        excel_path = request.session.get(SESSION_EXCEL_KEY, "")
        excel_name = request.session.get(SESSION_EXCEL_NAME_KEY, "")

        if uploaded is not None:
            if not uploaded.name.lower().endswith(".xlsx"):
                context["error"] = _("Upload an Excel file (.xlsx).")
            elif uploaded.size > MAX_EXCEL_UPLOAD_BYTES:
                context["error"] = _("The Excel file exceeds the 20 MB limit.")
            else:
                old_path = request.session.get(SESSION_EXCEL_KEY, "")
                excel_path = _save_temp_excel(uploaded)
                excel_name = Path(uploaded.name).name
                if old_path and old_path != excel_path and os.path.exists(old_path):
                    try:
                        os.unlink(old_path)
                    except OSError:
                        pass
                request.session[SESSION_EXCEL_KEY] = excel_path
                request.session[SESSION_EXCEL_NAME_KEY] = excel_name
                context["excel_name"] = excel_name

        if not context["error"]:
            if not excel_path:
                context["error"] = _("Select the standard order file (.xlsx).")
            else:
                request.session[SESSION_FOLDER_KEY] = folder_path
                request.session[SESSION_BB_FOLDER_KEY] = bb_folder_path
                request.session[SESSION_BB_ENABLED_KEY] = bb_enabled
                request.session[SESSION_DUPLEX_KEY] = duplex
                request.session[SESSION_PLACEHOLDER_KEY] = include_placeholder
                report_po, report_bb, err = _build_reports_from_inputs(
                    excel_path=excel_path,
                    folder_path=folder_path,
                    bb_folder_path=bb_folder_path,
                    bb_enabled=bb_enabled,
                    duplex=duplex,
                    selected_choices=selected_choices,
                )
                context["report_po"] = report_po
                context["report_bb"] = report_bb
                context["error"] = err
                if report_po is not None:
                    bb_by_delivery = {}
                    bb_unrecognized = []
                    if report_bb is not None:
                        for r in report_bb.rows:
                            if r.status == "unrecognized":
                                bb_unrecognized.append(r)
                            else:
                                bb_by_delivery[r.delivery] = r
                    context["bb_by_delivery"] = bb_by_delivery
                    context["bb_unrecognized"] = bb_unrecognized
                    merged_rows = []
                    for row in report_po.rows:
                        bb_row = bb_by_delivery.get(row.delivery)
                        merged_rows.append({"row": row, "bb_row": bb_row})
                    context["merged_rows"] = merged_rows
                    context["manual_rows"] = [r for r in report_po.rows if r.status == "manual"]
                    read_errors = list(report_po.read_errors or [])
                    if report_bb is not None:
                        read_errors.extend(report_bb.read_errors or [])
                    context["read_errors"] = read_errors

    if request.headers.get("HX-Request") == "true":
        return render(request, "documents/partials/po_print_results.html", context)

    return render(request, "documents/print_po.html", context)


@login_required
@require_http_methods(["POST"])
def print_po_download(request: HttpRequest) -> HttpResponse:
    excel_path = request.session.get(SESSION_EXCEL_KEY, "")
    excel_name = request.session.get(SESSION_EXCEL_NAME_KEY, "")
    folder_path = request.POST.get("folder_path", "").strip() or request.session.get(
        SESSION_FOLDER_KEY, ""
    )
    if not folder_path:
        return HttpResponse(
            _("Chọn folder PO trước khi tải PDF."),
            status=400,
            content_type="text/plain; charset=utf-8",
        )
    bb_enabled = request.POST.get("bb_enabled") == "on" or request.session.get(
        SESSION_BB_ENABLED_KEY, False
    )
    duplex = request.POST.get("duplex") == "on"
    include_placeholder = request.POST.get("include_placeholder") == "on"
    selected_choices = _extract_selected_choices(request.POST)

    report_po, _report_bb, err = _build_reports_from_inputs(
        excel_path=excel_path,
        folder_path=folder_path,
        bb_folder_path=request.POST.get("bb_folder_path", "").strip(),
        bb_enabled=bb_enabled,
        duplex=duplex,
        selected_choices=selected_choices,
    )
    if err or report_po is None:
        return HttpResponse(
            _("Could not create the PDF file."),
            status=400,
            content_type="text/plain; charset=utf-8",
        )

    unchosen = [row.delivery for row in report_po.rows if row.status == "choose"]
    if unchosen:
        return HttpResponse(
            _("Choose a file for these deliveries first: %(deliveries)s")
            % {"deliveries": ", ".join(unchosen)},
            status=400,
            content_type="text/plain; charset=utf-8",
        )

    pdf_bytes, _page_count = merge_po_pdf(
        rows=report_po.rows,
        duplex=duplex,
        include_missing_placeholder=include_placeholder,
    )
    filename = _output_filename(excel_name)
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


@login_required
@require_http_methods(["POST"])
def print_po_browse_folder(request: HttpRequest) -> HttpResponse:
    """Mở hộp thoại chọn thư mục Windows (tkinter) và trả về đường dẫn.

    Chỉ nhận request từ localhost (127.0.0.1 / ::1), yêu cầu đăng nhập và CSRF.
    Hủy hộp thoại thì trả về chuỗi rỗng (giữ nguyên ô trên giao diện).
    """
    client_ip = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[
        0
    ].strip() or request.META.get("REMOTE_ADDR", "")
    if client_ip not in ("127.0.0.1", "::1", "localhost"):
        return HttpResponse("Forbidden", status=403, content_type="text/plain; charset=utf-8")

    script = (
        "import tkinter as tk\n"
        "from tkinter import filedialog\n"
        "root = tk.Tk()\n"
        "root.withdraw()\n"
        "root.attributes('-topmost', True)\n"
        "try:\n"
        "    path = filedialog.askdirectory(title='Chon thu muc')\n"
        "finally:\n"
        "    root.destroy()\n"
        "print(path or '')\n"
    )
    try:
        result = subprocess.run(  # noqa: S603
            [sys.executable, "-c", script],
            capture_output=True,
            text=True,
            timeout=120,
        )
    except Exception as exc:
        return JsonResponse({"error": str(exc)}, status=500)

    return JsonResponse({"path": result.stdout.strip()})
