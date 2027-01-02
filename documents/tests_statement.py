import re
from datetime import date, datetime, timedelta
from datetime import timezone as dt_timezone
from html import unescape
from io import BytesIO

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from openpyxl import load_workbook

from documents.models import ImportBatch, ImportSheet, Shipment, ShipmentLine
from documents.services.shipment_statement import (
    WAREHOUSE_LONG_AN,
    WAREHOUSE_THU_DUC,
    build_shipment_statement,
    warehouse_for_truck,
)
from documents.statement_views import _statement_page_items


class ShipmentStatementTestData:
    statement_date = date(2026, 5, 10)

    def create_batch(
        self, *, statement_date=None, is_active=True, source_filename="fake-workbook.xlsx"
    ):
        batch = ImportBatch.objects.create(
            statement_date=statement_date or self.statement_date,
            source_filename=source_filename,
            file_sha256="b" * 64,
            imported_by=self.user,
            is_active=is_active,
            sheet_count=1,
            line_count=1,
            shipment_count=1,
        )
        ImportSheet.objects.create(
            batch=batch, name="Fake Sheet", position=0, line_count=1, shipment_count=1
        )
        return batch

    def create_shipment(self, shipment_no, *, batch=None):
        return Shipment.objects.create(
            batch=batch or self.batch,
            shipment_no=shipment_no,
        )

    def add_line(
        self,
        shipment,
        *,
        truck="TRUCK-A",
        delivery=91001,
        material="1030HDC",
        pc=1,
        customer="Customer A",
        source_row=2,
    ):
        return ShipmentLine.objects.create(
            shipment=shipment,
            source_sheet="Fake Sheet",
            source_row=source_row,
            truck_code=truck,
            delivery_no=delivery,
            customer_name=customer,
            material_code=material,
            pc=pc,
        )


class ShipmentStatementLogicTests(ShipmentStatementTestData, TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="statement-test-user")
        self.batch = self.create_batch()

    def statement_for(self, shipment_numbers=None, *, sort_order="asc"):
        lines = ShipmentLine.objects.filter(shipment__batch=self.batch).select_related("shipment")
        if shipment_numbers is not None:
            lines = lines.filter(shipment__shipment_no__in=shipment_numbers)
        return build_shipment_statement(
            lines.order_by("shipment__shipment_no", "pk"), sort_order=sort_order
        )

    def test_invoice_count_excludes_delivery_with_only_material_514(self):
        shipment = self.create_shipment(800001)
        self.add_line(shipment, delivery=91001, material="1030HDC")
        self.add_line(shipment, delivery=91002, material="514", pc=3, source_row=3)
        self.add_line(shipment, delivery=91001, material="0720F", source_row=4)

        row = self.statement_for().rows[0]

        self.assertEqual(row.invoice_count, 1)

    def test_pallet_only_shipment_has_blank_invoice_and_pallet_count(self):
        shipment = self.create_shipment(800002)
        self.add_line(shipment, material="514", pc=4)

        row = self.statement_for().rows[0]

        self.assertIsNone(row.invoice_count)
        self.assertEqual(row.pallet_count, 4)

    def test_zero_crates_pallets_and_co2_are_blank(self):
        shipment = self.create_shipment(800003)
        self.add_line(shipment, material="OTHER", pc=0)

        row = self.statement_for().rows[0]

        self.assertIsNone(row.crate_count)
        self.assertIsNone(row.pallet_count)
        self.assertIsNone(row.co2_count)

    def test_customer_names_are_unique_ordered_and_exclude_material_514(self):
        shipment = self.create_shipment(800004)
        self.add_line(shipment, delivery=91001, customer="Customer A")
        self.add_line(
            shipment,
            delivery=91002,
            material="0720F",
            customer="Customer A",
            source_row=3,
        )
        self.add_line(
            shipment,
            delivery=91003,
            material="514",
            customer="Customer Hidden",
            source_row=4,
        )
        self.add_line(
            shipment,
            delivery=91004,
            material="OTHER",
            customer="Customer B",
            source_row=5,
        )

        row = self.statement_for().rows[0]

        self.assertEqual(row.customer_names, "Customer A, Customer B")

    def test_blank_customer_names_are_omitted_from_statement_list(self):
        shipment = self.create_shipment(800022)
        self.add_line(shipment, customer="")
        self.add_line(shipment, customer="   ", source_row=3)
        self.add_line(shipment, customer="Customer A", source_row=4)

        row = self.statement_for().rows[0]

        self.assertEqual(row.customer_names, "Customer A")
        self.assertNotIn('""', row.customer_names)

    def test_customer_names_rank_by_frequency_then_first_source_row_and_limit_three(self):
        shipment = self.create_shipment(800020)
        rows = [
            (" A ", "1030HDC"),
            ("B", "1030HDC"),
            ("A", "0720F"),
            ("C", "1030HDC"),
            ("C", "1030HDC"),
            ("D", "1030HDC"),
            ("E", "1030HDC"),
            ("   ", "1030HDC"),
            ("Ignored pallet customer", "514"),
        ]
        for source_row, (customer, material) in enumerate(rows, start=2):
            self.add_line(
                shipment,
                customer=customer,
                material=material,
                source_row=source_row,
            )

        row = self.statement_for().rows[0]

        self.assertEqual(row.customer_names, "A, C, B")
        self.assertNotIn("+", row.customer_names)
        self.assertNotIn("Ignored", row.customer_names)
        self.assertNotIn("D", row.customer_names)

    def test_customer_ties_use_smallest_source_row_not_input_iteration_order(self):
        shipment = self.create_shipment(800021)
        for source_row, customer in ((10, "A"), (5, "B"), (2, "A"), (7, "B")):
            self.add_line(
                shipment,
                customer=customer,
                material="1030HDC",
                source_row=source_row,
            )

        row = self.statement_for().rows[0]

        self.assertEqual(row.customer_names, "A, B")

    def test_adjacent_shipments_with_same_truck_repeat_truck_for_each_shipment(self):
        first = self.create_shipment(800005)
        second = self.create_shipment(800006)
        self.add_line(first, truck="TRUCK-A")
        self.add_line(second, truck="TRUCK-A", source_row=3)

        rows = self.statement_for().rows

        self.assertEqual([row.truck_code for row in rows], ["TRUCK-A", "TRUCK-A"])
        self.assertEqual([row.warehouse_label for row in rows], ["Thủ Đức", "Thủ Đức"])

    def test_warehouse_for_truck_detects_nn_suffix_as_long_an_and_defaults_thu_duc(self):
        cases = (
            ("50H 75556", WAREHOUSE_THU_DUC),
            ("  50H 75556  ", WAREHOUSE_THU_DUC),
            ("50H 76984_NN 8PL", WAREHOUSE_LONG_AN),
            ("51C 41360_NN 22PL", WAREHOUSE_LONG_AN),
            ("51D 05289_ NN 16PL", WAREHOUSE_LONG_AN),
            ("50h 76984_nn 8pl", WAREHOUSE_LONG_AN),
            ("  50H 76984_NN 8PL  ", WAREHOUSE_LONG_AN),
        )
        for truck_code, expected_warehouse in cases:
            with self.subTest(truck_code=truck_code):
                self.assertEqual(warehouse_for_truck(truck_code), expected_warehouse)

    def test_adjacent_shipments_same_truck_number_different_warehouse_are_not_merged(self):
        first = self.create_shipment(800011)
        second = self.create_shipment(800012)
        third = self.create_shipment(800013)
        self.add_line(first, truck="50H 76984_NN 8PL")
        self.add_line(second, truck="50H 76984", source_row=3)
        self.add_line(third, truck="50H 76984", source_row=4)

        rows = self.statement_for().rows

        self.assertEqual(
            [(row.truck_code, row.warehouse) for row in rows],
            [
                ("50H 76984", WAREHOUSE_LONG_AN),
                ("50H 76984", WAREHOUSE_THU_DUC),
                ("50H 76984", WAREHOUSE_THU_DUC),
            ],
        )

    def test_totals_sum_invoice_and_material_counts(self):
        first = self.create_shipment(800007)
        second = self.create_shipment(800008)
        self.add_line(first, delivery=91001, material="1030HDC", pc=3)
        self.add_line(first, delivery=91002, material="514", pc=2, source_row=3)
        self.add_line(first, delivery=91003, material="0720F", pc=4, source_row=4)
        self.add_line(second, delivery=91004, material="1030HDC", pc=1)
        self.add_line(second, delivery=91005, material="OTHER", pc=0, source_row=3)

        totals = self.statement_for().totals

        self.assertEqual(totals.invoice_count, 4)
        self.assertEqual(totals.crate_count, 4)
        self.assertEqual(totals.pallet_count, 2)
        self.assertEqual(totals.co2_count, 4)

    def test_shipment_numbers_sort_in_ascending_or_descending_order(self):
        first = self.create_shipment(800010)
        second = self.create_shipment(800009)
        self.add_line(first)
        self.add_line(second, source_row=3)
        lines = list(
            ShipmentLine.objects.filter(shipment__batch=self.batch)
            .select_related("shipment")
            .order_by("pk")
        )

        ascending = build_shipment_statement(lines, sort_order="asc")
        descending = build_shipment_statement(lines, sort_order="desc")

        self.assertEqual([row.shipment_no for row in ascending.rows], [800009, 800010])
        self.assertEqual([row.shipment_no for row in descending.rows], [800010, 800009])


class ShipmentStatementViewTests(ShipmentStatementTestData, TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="statement-view-user")
        self.client.force_login(self.user)
        self.url = reverse("documents:shipment_statement")

    def test_inactive_batch_is_not_included_for_selected_date(self):
        old_batch = self.create_batch(is_active=False)
        active_batch = self.create_batch()
        old_shipment = self.create_shipment(820001, batch=old_batch)
        active_shipment = self.create_shipment(820002, batch=active_batch)
        self.add_line(old_shipment, customer="Customer Old")
        self.add_line(active_shipment, customer="Customer A")

        response = self.client.get(
            self.url,
            {"date": self.statement_date.isoformat()},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "820002")
        self.assertNotContains(response, "820001")
        self.assertNotContains(response, "Customer Old")

    def test_single_sheet_shows_one_page_without_navigation_arrows(self):
        batch = self.create_batch()
        shipment = self.create_shipment(820005, batch=batch)
        self.add_line(shipment)

        response = self.client.get(self.url, {"date": self.statement_date.isoformat()})

        self.assertContains(response, '<nav class="mb-3 ml-auto flex w-fit gap-1.5"')
        self.assertContains(response, 'aria-current="page"')
        self.assertContains(response, ">1</a>")
        self.assertNotContains(response, 'aria-label="Previous page"')
        self.assertNotContains(response, 'aria-label="Next page"')
        self.assertNotContains(response, "…")

    def test_batch_selector_shows_one_file_and_updates_oob_for_new_date(self):
        first_date = self.statement_date
        only_batch = self.create_batch(
            statement_date=date(2026, 5, 11), source_filename="single-file.xlsx"
        )
        one_file_page = self.client.get(self.url, {"date": only_batch.statement_date.isoformat()})
        self.assertContains(one_file_page, "View recent file import")
        self.assertContains(one_file_page, '<select id="statement-batch" name="batch"')
        self.assertContains(one_file_page, "Latest import")
        self.assertContains(one_file_page, "single-file.xlsx")

        old_batch = self.create_batch(statement_date=first_date, source_filename="old-file.xlsx")
        self.create_batch(statement_date=first_date, source_filename="new-file.xlsx")
        response = self.client.get(
            self.url,
            {"date": only_batch.statement_date.isoformat(), "batch": old_batch.pk},
            HTTP_HX_REQUEST="true",
        )

        self.assertContains(response, 'id="statement-batch-control"')
        self.assertContains(response, 'hx-swap-oob="outerHTML"')
        self.assertContains(response, "View recent file import")
        self.assertContains(response, "Latest import")
        self.assertContains(response, "single-file.xlsx")

        no_files = self.client.get(
            self.url,
            {"date": "2026-05-12"},
            HTTP_HX_REQUEST="true",
        )
        self.assertContains(no_files, 'id="statement-batch-control"')
        self.assertContains(no_files, 'hx-swap-oob="outerHTML"')
        self.assertNotContains(no_files, "View recent file import")
        self.assertNotContains(no_files, '<select id="statement-batch"')

    def test_batch_selector_lists_current_users_files_and_chosen_file_updates_export(self):
        first = self.create_batch(source_filename="first-file.xlsx")
        first_shipment = self.create_shipment(820006, batch=first)
        self.add_line(first_shipment)
        second = self.create_batch(source_filename="second-file.xlsx")
        second_shipment = self.create_shipment(820007, batch=second)
        self.add_line(second_shipment)

        other_user = get_user_model().objects.create_user(username="other-picker-user")
        ImportBatch.objects.create(
            statement_date=self.statement_date,
            source_filename="private-file.xlsx",
            file_sha256="f" * 64,
            imported_by=other_user,
            sheet_count=1,
            line_count=1,
            shipment_count=1,
        )

        page = self.client.get(self.url, {"date": self.statement_date.isoformat()})
        self.assertContains(page, '<select id="statement-batch" name="batch"')
        self.assertContains(page, 'class="field select')
        self.assertNotContains(page, 'class="field select block')
        self.assertContains(page, "Latest import")
        self.assertContains(page, "first-file.xlsx")
        self.assertContains(page, "second-file.xlsx")
        self.assertContains(page, "data-export-sheet-name")
        self.assertContains(page, "Export this sheet")
        self.assertContains(page, "&amp;sheet=0")
        self.assertNotContains(page, "private-file.xlsx")

        selected = self.client.get(
            self.url,
            {"date": self.statement_date.isoformat(), "batch": first.pk},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(selected.context["batch"], first)
        self.assertContains(selected, str(first_shipment.shipment_no))
        self.assertNotContains(selected, str(second_shipment.shipment_no))
        self.assertContains(selected, f"batch={first.pk}")

    def test_page_number_ranges_only_use_ellipsis_for_two_or_more_hidden_pages(self):
        def display(total, current):
            return [
                "…" if item.get("ellipsis") else item["number"]
                for item in _statement_page_items(total, current)
            ]

        self.assertEqual(display(1, 0), [1])
        self.assertEqual(display(6, 3), [1, 2, 3, 4, 5, 6])
        self.assertEqual(display(10, 4), [1, "…", 4, 5, 6, "…", 10])
        self.assertEqual(display(10, 0), [1, 2, 3, 4, "…", 10])

    def test_malformed_or_foreign_batch_falls_back_to_latest_owned_batch(self):
        own_batch = self.create_batch()
        own_shipment = self.create_shipment(820003, batch=own_batch)
        self.add_line(own_shipment)

        other_user = get_user_model().objects.create_user(username="other-statement-user")
        foreign_batch = ImportBatch.objects.create(
            statement_date=self.statement_date,
            source_filename="private.xlsx",
            file_sha256="f" * 64,
            imported_by=other_user,
            sheet_count=1,
            line_count=1,
            shipment_count=1,
        )
        ImportSheet.objects.create(
            batch=foreign_batch, name="Fake Sheet", position=0, line_count=1, shipment_count=1
        )
        foreign_shipment = Shipment.objects.create(batch=foreign_batch, shipment_no=820004)
        self.add_line(foreign_shipment)

        for batch_id in ("abc", str(foreign_batch.pk)):
            with self.subTest(batch_id=batch_id):
                response = self.client.get(
                    self.url,
                    {"date": self.statement_date.isoformat(), "batch": batch_id},
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["batch"], own_batch)
                self.assertContains(response, str(own_shipment.shipment_no))
                self.assertNotContains(response, str(foreign_shipment.shipment_no))

    def test_selected_date_and_sort_use_htmx_fragment(self):
        batch = self.create_batch()
        later = self.create_shipment(820010, batch=batch)
        earlier = self.create_shipment(820009, batch=batch)
        self.add_line(later)
        self.add_line(earlier, source_row=3)

        response = self.client.get(
            self.url,
            {"date": self.statement_date.isoformat(), "sort": "desc"},
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "documents/partials/statement_table.html")
        self.assertEqual(
            [row.shipment_no for row in response.context["statement"].rows],
            [820010, 820009],
        )
        self.assertContains(response, 'id="statement-sort-control" hx-swap-oob="outerHTML"')
        self.assertContains(
            response,
            '<select id="statement-sort" name="sort" form="statement-filter-form" '
            'class="field select w-full">',
        )
        self.assertContains(response, 'value="desc" selected')
        self.assertNotContains(response, "M12 5v14m-7-7 7 7 7-7")
        self.assertNotContains(response, "M12 19V5m-7 7 7-7 7 7")

    def test_switching_sheet_keeps_selected_statement_date(self):
        batch = self.create_batch(statement_date=date(2026, 11, 11))
        first_shipment = self.create_shipment(820010, batch=batch)
        self.add_line(first_shipment)
        second_sheet = ImportSheet.objects.create(
            batch=batch, name="Second", position=1, line_count=1, shipment_count=1
        )
        shipment = self.create_shipment(820011, batch=batch)
        ShipmentLine.objects.create(
            shipment=shipment,
            source_sheet=second_sheet.name,
            source_row=2,
            truck_code="TRUCK-B",
            delivery_no=91011,
            customer_name="Customer B",
            material_code="1030HDC",
            pc=1,
        )

        response = self.client.get(
            self.url,
            {"date": "2026-11-11", "sort": "desc", "batch": batch.pk, "sheet": 0},
            HTTP_HX_REQUEST="true",
        )

        self.assertContains(response, "date=2026-11-11")
        self.assertContains(response, "sort=desc")
        self.assertContains(response, f"batch={batch.pk}")
        self.assertContains(response, "sheet=1")

    def test_statement_renders_selected_date_grouped_trucks_totals_and_customer(self):
        batch = self.create_batch()
        first = self.create_shipment(830001, batch=batch)
        second = self.create_shipment(830002, batch=batch)
        third = self.create_shipment(830003, batch=batch)
        self.add_line(first, truck="TRUCK-TEST-A", delivery=93001, material="1030HDC", pc=3)
        self.add_line(first, delivery=93002, material="514", pc=2, source_row=3)
        self.add_line(first, delivery=93003, material="0720F", pc=4, source_row=4)
        self.add_line(second, truck="TRUCK-TEST-A", delivery=93004, material="1030HDC", pc=1)
        self.add_line(second, delivery=93005, material="514", pc=1, source_row=3)
        self.add_line(second, delivery=93006, material="0720F", pc=2, source_row=4)
        self.add_line(third, truck="TRUCK-TEST-B", delivery=93007, material="1030HDC", pc=1)

        response = self.client.get(
            self.url,
            {"date": batch.statement_date.isoformat()},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f"NGÀY: {batch.statement_date:%d/%m/%Y}")
        self.assertContains(response, "TRUCK-TEST-A")
        self.assertContains(response, "TRUCK-TEST-B")
        self.assertContains(response, "Customer A")
        self.assertContains(response, "TỔNG:")
        html = response.content.decode()
        statement_html = html.split("<section class=", 1)[1].split("</section>", 1)[0]
        table_html = html.split("<table", 1)[1].split("</table>", 1)[0]
        self.assertIn("BẢNG KÊ NGÀY", html)
        self.assertIn('tabindex="0"', html)
        self.assertNotIn("sticky", table_html)
        self.assertIn("focus-visible:ring-2", html)
        self.assertIn("statement-grid", table_html)
        self.assertNotIn("<script", statement_html)
        self.assertNotIn("data-resize-handle", table_html)
        for resize_marker in (
            "statement-col-widths",
            "data-statement-resize-table",
            "data-resize-handle",
        ):
            self.assertNotIn(resize_marker, html)
        self.assertNotIn("Sẽ nộp", html)
        self.assertIn(
            'text-slate-500">6</th>',
            table_html,
        )
        letter_row = table_html.split("<thead", 1)[1].split("</thead>", 1)[0].split("</tr>", 1)[0]
        self.assertIn(">A</th>", letter_row)
        self.assertIn(">H</th>", letter_row)
        self.assertNotIn(">I</th>", letter_row)
        self.assertNotIn(">Y</th>", letter_row)
        self.assertNotIn(">Z</th>", letter_row)
        self.assertIn('colspan="6" rowspan="2"', table_html)
        self.assertIn('colspan="3" rowspan="2"', table_html)
        body = html.split("<tbody", 1)[1].split("</tbody>", 1)[0]
        self.assertEqual(body.count("TRUCK-TEST-A"), 2)
        totals = html.split("<tfoot", 1)[1].split("</tfoot>", 1)[0]
        for total in (5, 5, 3, 6):
            self.assertIn(f">{total}</td>", totals)

    def test_date_without_active_batch_shows_no_data_message(self):
        response = self.client.get(
            self.url,
            {"date": self.statement_date.isoformat()},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No data for this date")
        self.assertNotContains(response, "Shipment statement table")

    def test_zero_counts_render_blank_and_customer_text_is_escaped(self):
        batch = self.create_batch()
        shipment = self.create_shipment(820003, batch=batch)
        self.add_line(shipment, material="OTHER", pc=0, customer="Customer <script>")

        response = self.client.get(
            self.url,
            {"date": self.statement_date.isoformat()},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Customer &lt;script&gt;")
        self.assertNotContains(response, "Customer <script>")
        self.assertNotContains(response, ">0</td>")

    def test_statement_page_requires_login(self):
        self.client.logout()

        response = self.client.get(self.url)

        self.assertRedirects(response, f"/accounts/login/?next={self.url}")

    def test_web_statement_matches_exported_excel_cells_and_sheet_names(self):
        vn_tz = dt_timezone(timedelta(hours=7))
        # Intentionally differ from statement_date to confirm imported_at is ignored.
        imported_at = datetime(2026, 12, 18, 10, 0, tzinfo=vn_tz)
        statement_date = date(2026, 12, 20)
        batch = ImportBatch.objects.create(
            statement_date=statement_date,
            source_filename="parity.xlsx",
            file_sha256="a" * 64,
            imported_by=self.user,
            is_active=True,
            sheet_count=2,
            line_count=4,
            shipment_count=4,
        )
        ImportBatch.objects.filter(pk=batch.pk).update(imported_at=imported_at)
        batch.refresh_from_db()
        ImportSheet.objects.create(
            batch=batch, name="hcm", position=0, line_count=3, shipment_count=3
        )
        ImportSheet.objects.create(
            batch=batch, name="MK", position=1, line_count=1, shipment_count=1
        )
        fixtures = [
            ("hcm", 94001, "50H 75556", 2),
            ("hcm", 94002, "50H 75556", 3),
            ("hcm", 94003, "50H 76984_NN 8PL", 4),
            ("MK", 94004, "51D 05289_ NN 16PL", 2),
        ]
        for source_sheet, shipment_no, truck, source_row in fixtures:
            shipment = self.create_shipment(shipment_no, batch=batch)
            ShipmentLine.objects.create(
                shipment=shipment,
                source_sheet=source_sheet,
                source_row=source_row,
                truck_code=truck,
                delivery_no=95000 + shipment_no,
                customer_name="Demo Customer",
                material_code="1030HDC",
                pc=1,
            )

        export_url = reverse("documents:shipment_statement_export")
        export_response = self.client.get(
            export_url, {"date": statement_date.isoformat(), "batch": batch.pk}
        )
        self.assertEqual(export_response.status_code, 200)
        self.assertEqual(
            export_response["Content-Disposition"],
            'attachment; filename="BANG_KE_20.12.xlsx"',
        )
        workbook = load_workbook(BytesIO(export_response.content), data_only=False)
        self.assertEqual(workbook.sheetnames, ["20.12", "20.12MK"])

        for sheet_index, exported_name in enumerate(workbook.sheetnames):
            with self.subTest(sheet=exported_name):
                page = self.client.get(
                    self.url,
                    {
                        "date": statement_date.isoformat(),
                        "batch": batch.pk,
                        "sheet": sheet_index,
                    },
                )
                self.assertEqual(page.status_code, 200)
                self.assertEqual(page.context["export_sheet_names"], workbook.sheetnames)
                self.assertEqual(page.context["export_sheet_name"], exported_name)
                html = page.content.decode()
                excel_sheet = workbook[exported_name]

                self.assertEqual(excel_sheet["E3"].value, "NGÀY: 20/12/2026")
                self.assertIn(exported_name, html)
                self.assertIn(excel_sheet["E3"].value, html)

                tbody = html.split("<tbody", 1)[1].split("</tbody>", 1)[0]
                web_rows = re.findall(r"<tr[^>]*>(.*?)</tr>", tbody, flags=re.S)
                self.assertGreater(len(web_rows), 0)
                for row_offset, tr_html in enumerate(web_rows, start=6):
                    cells = [
                        unescape(re.sub(r"<[^>]+>", "", cell)).strip()
                        for cell in re.findall(r"<td[^>]*>(.*?)</td>", tr_html, flags=re.S)
                    ]
                    self.assertEqual(len(cells), 8)
                    self.assertEqual(
                        cells,
                        [
                            str(excel_sheet.cell(row_offset, column).value or "")
                            for column in range(1, 9)
                        ],
                    )

                if exported_name == "20.12":
                    self.assertEqual(tbody.count("Thủ Đức"), 2)
                    self.assertEqual(excel_sheet["B6"].value, "Thủ Đức")
                    self.assertEqual(excel_sheet["B7"].value, "Thủ Đức")
                else:
                    self.assertNotIn("Thủ Đức", tbody)
