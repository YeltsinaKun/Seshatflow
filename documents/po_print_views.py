"""Views for the Print PO page (HTMX + PDF download)."""

from __future__ import annotations

import os
import re
import tempfile
from datetime import datetime
from pathlib import Path

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods

from documents.services.po_print import (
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
SESSION_DUPLEX_KEY = "print_po_duplex"
SESSION_PLACEHOLDER_KEY = "print_po_placeholder"
DATE_IN_NAME_RE = re.compile(r"(\d{2}[.\-_]\d{2})")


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


def _build_report_from_inputs(
    excel_path: str,
    folder_path: str,
    duplex: bool,
    selected_choices: dict[str, str] | None = None,
) -> tuple[PrintPOReport | None, str | None]:
    if not excel_path or not os.path.isfile(excel_path):
        return None, _("The uploaded order file was not found. Please select it again.")
    try:
        scan = scan_po_folder(folder_path)
    except ValueError as exc:
        return None, str(exc)

    try:
        deliveries = read_colored_deliveries(excel_path)
    except Exception as exc:
        return None, _("Could not read the Excel file: %(error)s") % {"error": exc}

    report = match_po_deliveries(
        deliveries=deliveries,
        scan=scan,
        duplex=duplex,
        selected_choices=selected_choices,
    )
    return report, None


@login_required
@require_http_methods(["GET", "POST"])
def print_po(request: HttpRequest) -> HttpResponse:
    context: dict = {
        "excel_name": request.session.get(SESSION_EXCEL_NAME_KEY, ""),
        "folder_path": request.session.get(SESSION_FOLDER_KEY, ""),
        "duplex": request.session.get(SESSION_DUPLEX_KEY, True),
        "include_placeholder": request.session.get(SESSION_PLACEHOLDER_KEY, False),
        "report": None,
        "error": None,
    }

    if request.method == "POST":
        folder_path = request.POST.get("folder_path", "").strip()
        duplex = request.POST.get("duplex") == "on"
        include_placeholder = request.POST.get("include_placeholder") == "on"
        selected_choices = _extract_selected_choices(request.POST)

        context["folder_path"] = folder_path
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
                request.session[SESSION_DUPLEX_KEY] = duplex
                request.session[SESSION_PLACEHOLDER_KEY] = include_placeholder
                report, err = _build_report_from_inputs(
                    excel_path=excel_path,
                    folder_path=folder_path,
                    duplex=duplex,
                    selected_choices=selected_choices,
                )
                context["report"] = report
                context["error"] = err
                if report is not None:
                    context["manual_rows"] = [r for r in report.rows if r.status == "manual"]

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
    duplex = request.POST.get("duplex") == "on"
    include_placeholder = request.POST.get("include_placeholder") == "on"
    selected_choices = _extract_selected_choices(request.POST)

    report, err = _build_report_from_inputs(
        excel_path=excel_path,
        folder_path=folder_path,
        duplex=duplex,
        selected_choices=selected_choices,
    )
    if err or report is None:
        return HttpResponse(
            err or _("Could not create the PDF file."),
            status=400,
            content_type="text/plain; charset=utf-8",
        )

    unchosen = [row.delivery for row in report.rows if row.status == "choose"]
    if unchosen:
        return HttpResponse(
            _("Choose a file for these deliveries first: %(deliveries)s")
            % {"deliveries": ", ".join(unchosen)},
            status=400,
            content_type="text/plain; charset=utf-8",
        )

    pdf_bytes, _page_count = merge_po_pdf(
        rows=report.rows,
        duplex=duplex,
        include_missing_placeholder=include_placeholder,
    )
    filename = _output_filename(excel_name)
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response
