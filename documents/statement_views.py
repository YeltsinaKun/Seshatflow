from datetime import date

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseNotFound
from django.shortcuts import render
from django.utils import timezone
from django.utils.http import content_disposition_header
from django.views.decorators.http import require_GET

from documents.models import ImportBatch, ShipmentLine
from documents.services.shipment_statement import build_shipment_statement
from documents.services.shipment_statement_export import (
    build_statement_workbook,
    build_statement_workbook_for_sheets,
    export_sheet_title,
    export_sheet_titles,
    file_date_for,
)


@login_required
@require_GET
def shipment_statement(request):
    raw_date = request.GET.get("date", timezone.localdate().isoformat())
    sort_order = _statement_sort_order(request)
    is_htmx = request.headers.get("HX-Request") == "true"
    try:
        statement_date = date.fromisoformat(raw_date)
    except ValueError:
        template_name = _statement_template(request)
        return render(
            request,
            template_name,
            {
                "error_message": "Choose a valid date.",
                "sort_order": sort_order,
                "is_htmx": is_htmx,
                "can_export": False,
                "can_export_sheet": False,
                "batch": None,
                "statement_batches": [],
                "selected_batch_id": "",
            },
            status=400,
        )

    batch, sheet_names = _get_statement_data(statement_date, request.user, request.GET.get("batch"))
    try:
        sheet_index = int(request.GET.get("sheet", "0"))
    except ValueError:
        sheet_index = 0
    sheet_index = max(0, min(sheet_index, len(sheet_names) - 1)) if sheet_names else 0
    sheet_name = sheet_names[sheet_index] if sheet_names else None
    statement = _statement_for_sheet(batch, sheet_name, sort_order)
    can_export = bool(
        batch and sheet_names and ShipmentLine.objects.filter(shipment__batch=batch).exists()
    )
    can_export_sheet = bool(batch and statement and statement.rows)
    requested_batch_id = _parse_batch_id(request.GET.get("batch"))
    selected_batch_id = batch.pk if batch is not None and requested_batch_id == batch.pk else None
    statement_batches = ImportBatch.objects.filter(
        imported_by=request.user, statement_date=statement_date, is_active=True
    ).order_by("-imported_at", "-pk")

    file_date = file_date_for(statement_date)
    export_sheet_names = export_sheet_titles(sheet_names, file_date) if sheet_names else []
    export_sheet_name = export_sheet_names[sheet_index] if export_sheet_names else None

    return render(
        request,
        _statement_template(request),
        {
            "selected_date": statement_date,
            "file_date": file_date,
            "sort_order": sort_order,
            "batch": batch,
            "statement": statement,
            "statement_sheets": sheet_names,
            "export_sheet_names": export_sheet_names,
            "export_sheet_name": export_sheet_name,
            "sheet_index": sheet_index,
            "sheet_name": sheet_name,
            "page_items": _statement_page_items(len(sheet_names), sheet_index),
            "statement_batches": statement_batches,
            "selected_batch_id": selected_batch_id,
            "is_htmx": is_htmx,
            "can_export": can_export,
            "can_export_sheet": can_export_sheet,
        },
    )


@login_required
@require_GET
def shipment_statement_export(request):
    raw_date = request.GET.get("date", timezone.localdate().isoformat())
    try:
        statement_date = date.fromisoformat(raw_date)
    except ValueError:
        return HttpResponseBadRequest("Choose a valid date.")

    sort_order = _statement_sort_order(request)
    raw_batch_id = request.GET.get("batch")
    batch, sheet_names = _get_statement_data(statement_date, request.user, raw_batch_id)
    batch_id = _parse_batch_id(raw_batch_id)
    if raw_batch_id is not None and (batch_id is None or batch is None or batch.pk != batch_id):
        return HttpResponseNotFound("No shipment statement data for this batch.")
    file_date = file_date_for(statement_date)
    raw_sheet_index = request.GET.get("sheet")
    if raw_sheet_index is None:
        if batch is None or not sheet_names:
            return HttpResponseNotFound("No shipment statement data for this date.")
        statements = [
            (sheet_name, _statement_for_sheet(batch, sheet_name, sort_order))
            for sheet_name in sheet_names
        ]
        if not any(statement and statement.rows for _, statement in statements):
            return HttpResponseNotFound("No shipment statement data for this date.")
        workbook_content = build_statement_workbook_for_sheets(
            statements, statement_date, file_date
        )
        filename = _statement_export_filename(file_date)
    else:
        try:
            sheet_index = int(raw_sheet_index)
        except ValueError:
            sheet_index = 0
        if not 0 <= sheet_index < len(sheet_names):
            return HttpResponseNotFound("No shipment statement data for this sheet.")
        sheet_name = sheet_names[sheet_index]
        statement = _statement_for_sheet(batch, sheet_name, sort_order)
        if batch is None or statement is None or not statement.rows:
            return HttpResponseNotFound("No shipment statement data for this date.")
        sheet_title = export_sheet_title(sheet_name, file_date)
        workbook_content = build_statement_workbook(
            statement, statement_date, sheet_title=sheet_title
        )
        filename = _statement_export_filename(file_date)

    response = HttpResponse(
        workbook_content,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = content_disposition_header(True, filename)
    return response


def _statement_sort_order(request):
    sort_order = request.GET.get("sort", "asc")
    return sort_order if sort_order in {"asc", "desc"} else "asc"


def _get_statement_data(statement_date, user, batch_id=None):
    batches = ImportBatch.objects.filter(
        imported_by=user, statement_date=statement_date, is_active=True
    )
    batch_id = _parse_batch_id(batch_id)
    batch = batches.filter(pk=batch_id).first() if batch_id is not None else None
    if batch is None:
        batch = batches.order_by("-imported_at", "-pk").first()
    if batch is None:
        return None, []
    sheet_names = list(batch.sheets.order_by("position").values_list("name", flat=True))
    return batch, sheet_names


def _parse_batch_id(raw_batch_id):
    try:
        return int(raw_batch_id)
    except (TypeError, ValueError):
        return None


def _statement_for_sheet(batch, sheet_name, sort_order):
    if batch is None or sheet_name is None:
        return None
    lines = ShipmentLine.objects.filter(
        shipment__batch=batch, source_sheet=sheet_name
    ).select_related("shipment")
    return build_shipment_statement(lines, sort_order=sort_order)


def _statement_page_items(total, current):
    if total <= 0:
        return []
    if total <= 5:
        pages = set(range(total))
    elif current <= 2:
        pages = set(range(4)) | {total - 1}
    elif current >= total - 3:
        pages = {0} | set(range(total - 4, total))
    else:
        pages = {0, current - 1, current, current + 1, total - 1}
    items = []
    previous = None
    for page in sorted(pages):
        if previous is not None:
            gap = page - previous
            if gap == 2:
                missing_page = previous + 1
                items.append(
                    {
                        "number": missing_page + 1,
                        "index": missing_page,
                        "current": missing_page == current,
                    }
                )
            elif gap > 2:
                items.append({"ellipsis": True})
        items.append({"number": page + 1, "index": page, "current": page == current})
        previous = page
    return items


def _statement_export_filename(file_date):
    return f"BANG_KE_{file_date:%d.%m}.xlsx"


def _statement_template(request):
    if request.headers.get("HX-Request") == "true":
        return "documents/partials/statement_table.html"
    return "documents/statement.html"
