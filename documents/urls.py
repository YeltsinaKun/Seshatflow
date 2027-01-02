from django.urls import path
from django.views.generic import RedirectView

from documents import import_views, po_print_views, statement_views

app_name = "documents"

urlpatterns = [
    path("shipment/create-statement/", import_views.shipment_import, name="shipment_import"),
    path(
        "shipment/import/",
        RedirectView.as_view(pattern_name="documents:shipment_import", permanent=False),
    ),
    path(
        "shipment/import/clear-history/",
        import_views.shipment_import_clear_history,
        name="shipment_import_clear_history",
    ),
    path(
        "shipment/import/<int:batch_id>/delete/",
        import_views.shipment_import_delete,
        name="shipment_import_delete",
    ),
    path("shipment/print-po/", po_print_views.print_po, name="print_po"),
    path("shipment/print-po/download/", po_print_views.print_po_download, name="print_po_download"),
    path(
        "shipment/print-po/browse-folder/",
        po_print_views.print_po_browse_folder,
        name="print_po_browse_folder",
    ),
    path("shipment/statement/", statement_views.shipment_statement, name="shipment_statement"),
    path(
        "shipment/statement/export/",
        statement_views.shipment_statement_export,
        name="shipment_statement_export",
    ),
]
