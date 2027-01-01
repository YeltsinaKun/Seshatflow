from datetime import date, timedelta
from io import BytesIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone
from openpyxl import Workbook

from documents.models import ImportBatch, ImportSheet, PendingImport, Shipment, ShipmentLine


def make_workbook():
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Demo sheet"
    sheet.append(["Truck", "Shipment", "Delivery", "Material", "PC.", "Name ship"])
    sheet.append(["TRUCK-DEMO", 88001, 99001, "1030HDC", 1, "Demo Customer"])
    stream = BytesIO()
    workbook.save(stream)
    return stream.getvalue()


class RecentImportTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="recent-import-user")
        self.client.force_login(self.user)
        self.import_url = reverse("documents:shipment_import")
        self.statement_url = reverse("documents:shipment_statement")
        self.clear_history_url = reverse("documents:shipment_import_clear_history")

    def create_batch(self, index, *, active=True, imported_at=None):
        batch = ImportBatch.objects.create(
            statement_date=date(2026, 1, 1) + timedelta(days=index),
            source_filename=f"demo-{index}.xlsx",
            file_sha256=f"{index:064x}",
            imported_by=self.user,
            is_active=active,
            sheet_count=1,
            line_count=index + 2,
            shipment_count=index + 1,
        )
        if imported_at is not None:
            ImportBatch.objects.filter(pk=batch.pk).update(imported_at=imported_at)
        return batch

    def add_batch_rows(self, batch, *, shipment_no, delivery_no, sheet_name="Demo sheet"):
        sheet = ImportSheet.objects.create(
            batch=batch,
            name=sheet_name,
            position=0,
            line_count=1,
            shipment_count=1,
        )
        shipment = Shipment.objects.create(batch=batch, shipment_no=shipment_no)
        line = ShipmentLine.objects.create(
            shipment=shipment,
            source_sheet=sheet_name,
            source_row=2,
            truck_code="TRUCK-DEMO",
            delivery_no=delivery_no,
            customer_name="Demo Customer",
            material_code="1030HDC",
            pc=1,
        )
        return sheet, shipment, line

    def test_empty_state_is_shown(self):
        response = self.client.get(self.import_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="recent-imports"')
        self.assertContains(response, "Recent imports")
        self.assertContains(response, "No imports yet")
        self.assertContains(response, "Delete all imports")
        self.assertContains(response, "disabled")

    def test_recent_list_is_limited_ordered_and_links_only_active_batches(self):
        now = timezone.now()
        for index in range(12):
            self.create_batch(
                index, active=index % 2 == 0, imported_at=now + timedelta(minutes=index)
            )

        response = self.client.get(self.import_url)
        html = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(html.count('id="recent-imports"'), 1)
        self.assertLess(html.index("demo-11.xlsx"), html.index("demo-10.xlsx"))
        self.assertLess(html.index("demo-10.xlsx"), html.index("demo-2.xlsx"))
        self.assertNotContains(response, "demo-1.xlsx")
        self.assertNotContains(response, "demo-0.xlsx")
        self.assertContains(response, "Active")
        self.assertContains(response, "Replaced")
        self.assertContains(response, "View statement")
        self.assertContains(response, f"{self.statement_url}?date=2026-01-11")
        self.assertNotContains(response, f"{self.statement_url}?date=2026-01-12")
        self.assertEqual(html.count('aria-label="View statement"'), 5)
        self.assertEqual(html.count('class="lucide lucide-file-text size-4"'), 5)
        self.assertEqual(html.count('aria-label="Delete import '), 10)
        self.assertContains(
            response,
            'hx-confirm="Delete demo-11.xlsx (delivery date: 12/01/2026, imported at:',
        )
        self.assertContains(response, "This cannot be undone.")
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, 'hx-confirm="Delete only your import history')
        self.assertContains(response, "This will not affect other users.")

    def test_delete_confirmation_and_accessible_name_are_translated(self):
        self.create_batch(0)

        response = self.client.get(self.import_url, HTTP_ACCEPT_LANGUAGE="vi")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-label="Xóa lần nhập demo-0.xlsx"')
        self.assertContains(
            response,
            "Xóa demo-0.xlsx (ngày giao: 01/01/2026, nhập lúc:",
        )
        self.assertContains(response, "Thao tác này không thể hoàn tác.")

    def test_recent_list_only_shows_batches_owned_by_current_user(self):
        self.create_batch(0)
        other_user = get_user_model().objects.create_user(username="other-recent-import-user")
        ImportBatch.objects.create(
            statement_date=date(2026, 1, 1),
            source_filename="private-other-user.xlsx",
            file_sha256="f" * 64,
            imported_by=other_user,
            sheet_count=1,
            line_count=1,
            shipment_count=1,
        )

        response = self.client.get(self.import_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "demo-0.xlsx")
        self.assertNotContains(response, "private-other-user.xlsx")
        self.assertNotContains(response, other_user.username)

    def test_recent_import_query_count_does_not_grow_with_batch_count(self):
        for index in range(10):
            self.create_batch(index)

        with self.assertNumQueries(4):
            self.client.get(self.import_url)

    def test_clear_all_imports_deletes_history_and_statement_rows_but_keeps_draft(self):
        batch = self.create_batch(0)
        sheet = ImportSheet.objects.create(
            batch=batch,
            name="Demo sheet",
            position=0,
            line_count=1,
            shipment_count=1,
        )
        self.create_batch(1, active=False)
        other_user = get_user_model().objects.create_user(username="other-history-user")
        other_batch = ImportBatch.objects.create(
            statement_date=date(2026, 1, 1),
            source_filename="other-user.xlsx",
            file_sha256="e" * 64,
            imported_by=other_user,
            sheet_count=1,
            line_count=1,
            shipment_count=1,
        )
        other_shipment = Shipment.objects.create(batch=other_batch, shipment_no=88002)
        other_sheet = ImportSheet.objects.create(
            batch=other_batch,
            name="Other sheet",
            position=0,
            line_count=1,
            shipment_count=1,
        )
        other_line = ShipmentLine.objects.create(
            shipment=other_shipment,
            source_sheet="Other sheet",
            source_row=2,
            truck_code="TRUCK-OTHER",
            delivery_no=99002,
            customer_name="Other Customer",
            material_code="1030HDC",
            pc=1,
        )
        shipment = Shipment.objects.create(batch=batch, shipment_no=88001)
        ShipmentLine.objects.create(
            shipment=shipment,
            source_sheet="Demo sheet",
            source_row=2,
            truck_code="TRUCK-DEMO",
            delivery_no=99001,
            customer_name="Demo Customer",
            material_code="1030HDC",
            pc=1,
        )
        PendingImport.objects.create(
            user=self.user,
            source_filename="pending-demo.xlsx",
            file_sha256="d" * 64,
            file_data=b"fake pending workbook",
            statement_date=date(2026, 6, 10),
        )

        response = self.client.post(self.clear_history_url, HTTP_HX_REQUEST="true")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="recent-imports"')
        self.assertContains(response, "No imports yet")
        self.assertEqual(ImportBatch.objects.count(), 1)
        self.assertFalse(ImportBatch.objects.filter(imported_by=self.user).exists())
        self.assertFalse(ImportSheet.objects.filter(pk=sheet.pk).exists())
        self.assertTrue(ImportSheet.objects.filter(pk=other_sheet.pk).exists())
        self.assertFalse(Shipment.objects.filter(batch__imported_by=self.user).exists())
        self.assertFalse(
            ShipmentLine.objects.filter(shipment__batch__imported_by=self.user).exists()
        )
        self.assertEqual(Shipment.objects.count(), 1)
        self.assertEqual(ShipmentLine.objects.count(), 1)
        self.assertTrue(ImportBatch.objects.filter(pk=other_batch.pk).exists())
        self.assertTrue(Shipment.objects.filter(pk=other_shipment.pk).exists())
        self.assertTrue(ShipmentLine.objects.filter(pk=other_line.pk).exists())
        self.assertEqual(PendingImport.objects.count(), 1)

    def test_clear_all_imports_requires_login_and_post(self):
        self.client.logout()

        response = self.client.post(self.clear_history_url)

        self.assertEqual(response.status_code, 302)

        self.client.force_login(self.user)
        response = self.client.get(self.clear_history_url)

        self.assertEqual(response.status_code, 405)

    def test_delete_single_import_removes_only_its_data_and_refreshes_recent_list(self):
        batch = self.create_batch(0)
        sheet, shipment, line = self.add_batch_rows(batch, shipment_no=88001, delivery_no=99001)
        remaining_batch = self.create_batch(1, active=False)
        remaining_sheet, remaining_shipment, remaining_line = self.add_batch_rows(
            remaining_batch, shipment_no=88002, delivery_no=99002, sheet_name="Other sheet"
        )
        pending = PendingImport.objects.create(
            user=self.user,
            source_filename="pending-demo.xlsx",
            file_sha256="d" * 64,
            file_data=b"fake pending workbook",
            statement_date=date(2026, 6, 10),
        )

        response = self.client.post(
            reverse("documents:shipment_import_delete", args=[batch.pk]),
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="recent-imports"')
        self.assertContains(response, remaining_batch.source_filename)
        self.assertNotContains(response, batch.source_filename)
        self.assertFalse(ImportBatch.objects.filter(pk=batch.pk).exists())
        self.assertTrue(ImportBatch.objects.filter(pk=remaining_batch.pk).exists())
        self.assertFalse(ImportSheet.objects.filter(pk=sheet.pk).exists())
        self.assertFalse(Shipment.objects.filter(pk=shipment.pk).exists())
        self.assertFalse(ShipmentLine.objects.filter(pk=line.pk).exists())
        self.assertTrue(ImportSheet.objects.filter(pk=remaining_sheet.pk).exists())
        self.assertTrue(Shipment.objects.filter(pk=remaining_shipment.pk).exists())
        self.assertTrue(ShipmentLine.objects.filter(pk=remaining_line.pk).exists())
        self.assertTrue(PendingImport.objects.filter(pk=pending.pk).exists())

    def test_delete_active_import_keeps_replaced_batch_inactive_and_statement_loads(self):
        replaced_batch = self.create_batch(0, active=False)
        active_batch = self.create_batch(0)

        response = self.client.post(
            reverse("documents:shipment_import_delete", args=[active_batch.pk]),
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 200)
        replaced_batch.refresh_from_db()
        self.assertFalse(replaced_batch.is_active)
        self.assertFalse(ImportBatch.objects.filter(pk=active_batch.pk).exists())
        statement = self.client.get(
            self.statement_url,
            {"date": active_batch.statement_date.isoformat()},
        )
        self.assertEqual(statement.status_code, 200)

    def test_delete_last_import_shows_empty_state_and_disables_clear_all(self):
        batch = self.create_batch(0)

        response = self.client.post(
            reverse("documents:shipment_import_delete", args=[batch.pk]),
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No imports yet")
        self.assertContains(response, "Delete all imports")
        self.assertContains(response, "disabled")

    def test_delete_import_without_htmx_redirects_to_import_page(self):
        batch = self.create_batch(0)

        response = self.client.post(reverse("documents:shipment_import_delete", args=[batch.pk]))

        self.assertRedirects(response, self.import_url)
        self.assertFalse(ImportBatch.objects.filter(pk=batch.pk).exists())

    def test_delete_other_users_import_returns_404_without_touching_its_data(self):
        other_user = get_user_model().objects.create_user(username="other-delete-user")
        other_batch = ImportBatch.objects.create(
            statement_date=date(2026, 1, 1),
            source_filename="private-other-user.xlsx",
            file_sha256="f" * 64,
            imported_by=other_user,
            sheet_count=1,
            line_count=1,
            shipment_count=1,
        )
        sheet, shipment, line = self.add_batch_rows(
            other_batch, shipment_no=88003, delivery_no=99003
        )

        response = self.client.post(
            reverse("documents:shipment_import_delete", args=[other_batch.pk]),
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(ImportBatch.objects.filter(pk=other_batch.pk).exists())
        self.assertTrue(ImportSheet.objects.filter(pk=sheet.pk).exists())
        self.assertTrue(Shipment.objects.filter(pk=shipment.pk).exists())
        self.assertTrue(ShipmentLine.objects.filter(pk=line.pk).exists())

    def test_delete_missing_import_requests_refresh_for_htmx(self):
        response = self.client.post(
            reverse("documents:shipment_import_delete", args=[999999]),
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.headers["HX-Refresh"], "true")

    def test_delete_import_requires_login_and_post(self):
        batch = self.create_batch(0)
        delete_url = reverse("documents:shipment_import_delete", args=[batch.pk])
        self.client.logout()

        response = self.client.post(delete_url)

        self.assertEqual(response.status_code, 302)
        self.client.force_login(self.user)

        response = self.client.get(delete_url)

        self.assertEqual(response.status_code, 405)

    def test_delete_import_requires_csrf_token(self):
        batch = self.create_batch(0)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)

        response = client.post(reverse("documents:shipment_import_delete", args=[batch.pk]))

        self.assertEqual(response.status_code, 403)
        self.assertTrue(ImportBatch.objects.filter(pk=batch.pk).exists())

    def test_delete_import_rolls_back_all_rows_when_a_child_delete_fails(self):
        batch = self.create_batch(0)
        sheet, shipment, line = self.add_batch_rows(batch, shipment_no=88001, delivery_no=99001)

        with (
            patch(
                "documents.import_views.Shipment.objects.filter",
                side_effect=RuntimeError("simulated delete failure"),
            ),
            self.assertRaisesRegex(RuntimeError, "simulated delete failure"),
        ):
            self.client.post(
                reverse("documents:shipment_import_delete", args=[batch.pk]),
                HTTP_HX_REQUEST="true",
            )

        self.assertTrue(ImportBatch.objects.filter(pk=batch.pk).exists())
        self.assertTrue(ImportSheet.objects.filter(pk=sheet.pk).exists())
        self.assertTrue(Shipment.objects.filter(pk=shipment.pk).exists())
        self.assertTrue(ShipmentLine.objects.filter(pk=line.pk).exists())

    def test_successful_import_returns_oob_recent_list_and_full_page_has_one_id(self):
        content = make_workbook()
        upload = SimpleUploadedFile("new-demo.xlsx", content)
        validated = self.client.post(
            self.import_url,
            {"action": "validate", "workbook": upload, "statement_date": "2026-06-10"},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(validated.status_code, 200)
        pending = PendingImport.objects.get(user=self.user)

        imported = self.client.post(
            self.import_url,
            {
                "action": "save",
                "draft_sha256": pending.file_sha256,
                "statement_date": "2026-06-10",
            },
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(imported.status_code, 200)
        self.assertContains(imported, 'id="recent-imports" hx-swap-oob="true"')
        self.assertContains(imported, "new-demo.xlsx")
        self.assertContains(imported, "Active")
        self.assertFalse(PendingImport.objects.exists())

        full_page = self.client.get(self.import_url)
        self.assertEqual(full_page.content.decode().count('id="recent-imports"'), 1)
        self.assertNotContains(full_page, "hx-swap-oob")
