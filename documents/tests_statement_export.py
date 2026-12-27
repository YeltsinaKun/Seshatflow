from datetime import UTC, date, datetime, timedelta
from datetime import timezone as dt_timezone
from io import BytesIO

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from openpyxl import Workbook, load_workbook

from documents.models import ImportBatch, ImportSheet, Shipment, ShipmentLine
from documents.services.shipment_import import parse_shipment_workbook
from documents.services.shipment_statement import (
    WAREHOUSE_LONG_AN,
    WAREHOUSE_THU_DUC,
    ShipmentStatement,
    StatementRow,
    StatementTotals,
)
from documents.services.shipment_statement_export import (
    COLUMN_WIDTHS,
    _unique_sheet_title,
    build_statement_workbook,
    build_statement_workbook_for_sheets,
    export_sheet_title,
    file_date_for,
)
from documents.services.shipment_store import store_shipment_import
from documents.statement_views import _statement_export_filename


def make_statement(row_count=1):
    rows = tuple(
        StatementRow(
            truck_code="TRUCK-DEMO" if index == 0 else "",
            shipment_no=91000 + index,
            invoice_count=None if index == 0 else 2,
            crate_count=3 if index == 0 else None,
            pallet_count=None,
            co2_count=1 if index == 0 else None,
            customer_names="Demo A, Demo B, Demo C",
        )
        for index in range(row_count)
    )
    return ShipmentStatement(
        rows=rows,
        totals=StatementTotals(invoice_count=2, crate_count=3, pallet_count=None, co2_count=1),
    )


class ShipmentStatementWorkbookTests(TestCase):
    statement_date = date(2026, 5, 10)

    def test_file_date_is_the_selected_statement_date(self):
        cases = (
            (date(2026, 12, 20), date(2026, 12, 20)),
            (date(2026, 12, 31), date(2026, 12, 31)),
            (date(2026, 5, 10), date(2026, 5, 10)),
        )

        for statement_date, expected_file_date in cases:
            with self.subTest(statement_date=statement_date):
                self.assertEqual(file_date_for(statement_date), expected_file_date)

    def test_export_name_date_is_the_selected_statement_date(self):
        self.assertEqual(file_date_for(date(2026, 12, 27)), date(2026, 12, 27))

    def test_export_sheet_title_maps_hcm_and_mk_case_insensitively(self):
        export_date = date(2026, 12, 20)
        cases = (
            ("HCM", "20.12"),
            ("hcm", "20.12"),
            ("Sheet hcm 1", "20.12"),
            ("MK", "20.12MK"),
            ("mk", "20.12MK"),
            ("Don MK", "20.12MK"),
            ("HCM MK", "20.12"),
            ("Other", "Other"),
        )

        for source_name, expected_title in cases:
            with self.subTest(source_name=source_name):
                self.assertEqual(export_sheet_title(source_name, export_date), expected_title)

    def load_export(self, row_count=1):
        workbook_bytes = build_statement_workbook(make_statement(row_count), self.statement_date)
        return load_workbook(BytesIO(workbook_bytes), data_only=False)["BẢNG KÊ"]

    def test_workbook_layout_values_and_styles_match_statement_template(self):
        sheet = self.load_export()

        self.assertEqual(
            {column: sheet.column_dimensions[column].width for column in "ABCDEFGHI"}, COLUMN_WIDTHS
        )
        self.assertEqual(
            {str(cell_range) for cell_range in sheet.merged_cells.ranges},
            {"A1:A2", "B1:G2", "B3:D4", "E3:G3", "A7:C7"},
        )
        self.assertEqual(sheet["B1"].value, "BẢNG KÊ NGÀY")
        self.assertEqual(sheet["B3"].value, "HCM")
        self.assertEqual(sheet["E3"].value, "NGÀY: 10/05/2026")
        self.assertEqual(
            [sheet[f"{column}4"].value for column in "EFG"], ["1030HDC", "514", "0720F"]
        )
        self.assertEqual(
            [sheet[f"{column}5"].value for column in "ABCDEFGHI"],
            ["Truck", None, "SHIPMENT", "HOÁ ĐƠN", "KÉT NHỰA", "PALLET", "CO2", "KHÁCH HÀNG", None],
        )
        self.assertEqual(sheet["A6"].value, "TRUCK-DEMO")
        self.assertEqual(sheet["C6"].value, 91000)
        self.assertEqual(sheet["D6"].value, None)
        self.assertEqual(sheet["E6"].value, 3)
        self.assertEqual(sheet["F6"].value, None)
        self.assertEqual(sheet["G6"].value, 1)
        self.assertEqual(sheet["H6"].value, "Demo A, Demo B, Demo C")
        self.assertEqual(sheet["I6"].value, None)
        self.assertEqual(sheet["A7"].value, "TỔNG:")
        self.assertEqual(sheet["A7"].alignment.horizontal, "center")
        self.assertEqual(sheet["D7"].value, "=SUM(D6:D6)")
        self.assertEqual(sheet["E7"].value, "=SUM(E6:E6)")
        self.assertEqual(sheet["F7"].value, "=SUM(F6:F6)")
        self.assertEqual(sheet["G7"].value, "=SUM(G6:G6)")
        self.assertEqual(sheet["H7"].value, None)
        self.assertEqual(sheet["I7"].value, None)
        self.assertEqual(sheet["C6"].alignment.horizontal, "center")
        self.assertEqual(sheet["A6"].alignment.horizontal, "left")
        self.assertEqual(sheet["H6"].alignment.horizontal, "left")
        self.assertTrue(sheet["H6"].alignment.wrap_text)
        self.assertEqual(sheet["A6"].font.name, "Times New Roman")
        self.assertEqual(sheet["A6"].font.sz, 15)
        self.assertEqual(sheet["H6"].font.sz, 10)
        self.assertTrue(sheet["A6"].font.bold)
        self.assertEqual(sheet["H1"].border.left.style, None)
        self.assertEqual(sheet["I3"].border.right.style, None)
        self.assertEqual(sheet["A5"].border.left.style, "thin")
        self.assertEqual(sheet["H4"].border.right.style, "thin")
        self.assertEqual(sheet["I5"].border.right.style, "thin")
        self.assertEqual(sheet["H6"].border.bottom.style, "thin")
        self.assertEqual(sheet.page_setup.orientation, "landscape")
        self.assertEqual(sheet.page_setup.fitToWidth, 1)

    def test_totals_follow_the_last_data_row_for_multiple_statement_sizes(self):
        for row_count in (1, 19, 30):
            with self.subTest(row_count=row_count):
                sheet = self.load_export(row_count)
                last_data_row = row_count + 5
                total_row = row_count + 6
                self.assertIn(
                    f"A{total_row}:C{total_row}", {str(r) for r in sheet.merged_cells.ranges}
                )
                for column in "DEFG":
                    self.assertEqual(
                        sheet[f"{column}{total_row}"].value,
                        f"=SUM({column}6:{column}{last_data_row})",
                    )

    def test_empty_statement_is_rejected(self):
        empty_statement = make_statement(0)

        with self.assertRaises(ValueError):
            build_statement_workbook(empty_statement, self.statement_date)

    def test_blank_customer_names_export_as_an_empty_cell(self):
        statement = ShipmentStatement(
            rows=(
                StatementRow(
                    truck_code="TRUCK-FAKE",
                    shipment_no=123456,
                    invoice_count=1,
                    crate_count=None,
                    pallet_count=None,
                    co2_count=None,
                    customer_names="",
                ),
            ),
            totals=StatementTotals(
                invoice_count=1, crate_count=None, pallet_count=None, co2_count=None
            ),
        )

        sheet = load_workbook(BytesIO(build_statement_workbook(statement, self.statement_date)))[
            "BẢNG KÊ"
        ]

        self.assertFalse(sheet["H6"].value)

    def test_workbook_author_metadata_is_blank(self):
        workbook = load_workbook(
            BytesIO(build_statement_workbook(make_statement(), self.statement_date))
        )

        self.assertIsNone(workbook.properties.creator)
        self.assertIsNone(workbook.properties.lastModifiedBy)

    def test_multi_sheet_export_preserves_clean_unique_source_titles(self):
        workbook = load_workbook(
            BytesIO(
                build_statement_workbook_for_sheets(
                    [
                        ("Fake Sheet", make_statement()),
                        ("Second:Sheet/Name", make_statement()),
                        ("Second:Sheet/Name", make_statement()),
                    ],
                    self.statement_date,
                )
            )
        )

        self.assertEqual(
            workbook.sheetnames,
            ["Fake Sheet", "Second_Sheet_Name", "Second_Sheet_Name (2)"],
        )
        self.assertEqual(workbook["Fake Sheet"]["B1"].value, "BẢNG KÊ NGÀY")
        self.assertEqual(workbook["Second_Sheet_Name"]["E3"].value, "NGÀY: 10/05/2026")
        self.assertEqual(_unique_sheet_title("x" * 40, set()), "x" * 31)

    def test_warehouse_label_written_for_every_thu_duc_shipment(self):
        statement = ShipmentStatement(
            rows=(
                StatementRow(
                    truck_code="51C-12345",
                    shipment_no=91001,
                    invoice_count=1,
                    crate_count=None,
                    pallet_count=None,
                    co2_count=None,
                    customer_names="Demo A",
                    warehouse=WAREHOUSE_LONG_AN,
                ),
                StatementRow(
                    truck_code="51C-12345",
                    shipment_no=91002,
                    invoice_count=1,
                    crate_count=None,
                    pallet_count=None,
                    co2_count=None,
                    customer_names="Demo B",
                    warehouse=WAREHOUSE_THU_DUC,
                ),
                StatementRow(
                    truck_code="",
                    shipment_no=91003,
                    invoice_count=1,
                    crate_count=None,
                    pallet_count=None,
                    co2_count=None,
                    customer_names="Demo C",
                    warehouse=WAREHOUSE_THU_DUC,
                ),
            ),
            totals=StatementTotals(
                invoice_count=3, crate_count=None, pallet_count=None, co2_count=None
            ),
        )

        sheet = load_workbook(
            BytesIO(build_statement_workbook(statement, self.statement_date)), data_only=False
        )["BẢNG KÊ"]

        self.assertEqual(sheet["A6"].value, "51C-12345")
        self.assertFalse(sheet["B6"].value)
        self.assertEqual(sheet["A7"].value, "51C-12345")
        self.assertEqual(sheet["B7"].value, "Thủ Đức")
        self.assertEqual(sheet["B7"].data_type, "s")
        self.assertEqual(sheet["B7"].alignment.horizontal, "left")
        self.assertEqual(sheet["B7"].font.name, "Times New Roman")
        self.assertEqual(sheet["B7"].font.sz, 15)
        self.assertTrue(sheet["B7"].font.bold)
        self.assertFalse(sheet["A8"].value)
        self.assertFalse(sheet["B8"].value)

    def test_export_warning_lists_shipments_without_truck_codes(self):
        statement = ShipmentStatement(
            rows=(
                StatementRow(
                    truck_code="",
                    shipment_no=91003,
                    invoice_count=1,
                    crate_count=None,
                    pallet_count=None,
                    co2_count=None,
                    customer_names="Demo C",
                    warehouse=WAREHOUSE_THU_DUC,
                ),
            ),
            totals=StatementTotals(
                invoice_count=1, crate_count=None, pallet_count=None, co2_count=None
            ),
        )

        sheet = load_workbook(
            BytesIO(build_statement_workbook(statement, self.statement_date)), data_only=False
        )["BẢNG KÊ"]

        self.assertEqual(sheet["H3"].value, "CẢNH BÁO: Thiếu số xe cho shipment 91003")
        self.assertFalse(sheet["A6"].value)

    def test_user_text_that_looks_like_a_formula_remains_literal(self):
        statement = make_statement()
        formula_like_row = StatementRow(
            truck_code="=1+1",
            shipment_no=91000,
            invoice_count=None,
            crate_count=None,
            pallet_count=None,
            co2_count=None,
            customer_names='=HYPERLINK("https://example.invalid")',
        )
        statement = ShipmentStatement(rows=(formula_like_row,), totals=statement.totals)

        sheet = load_workbook(
            BytesIO(build_statement_workbook(statement, self.statement_date)), data_only=False
        )["BẢNG KÊ"]

        self.assertEqual(sheet["A6"].value, "=1+1")
        self.assertEqual(sheet["A6"].data_type, "s")
        self.assertEqual(sheet["H6"].data_type, "s")


class ShipmentStatementExportViewTests(TestCase):
    statement_date = date(2026, 5, 10)
    default_imported_at = datetime(2026, 5, 9, 10, 0, tzinfo=dt_timezone(timedelta(hours=7)))

    def setUp(self):
        self.user = get_user_model().objects.create_user(username="statement-export-test-user")
        self.export_url = reverse("documents:shipment_statement_export")
        self.statement_url = reverse("documents:shipment_statement")
        self.client.force_login(self.user)

    def create_batch(
        self,
        *,
        active=True,
        statement_date=None,
        imported_at=None,
        sheet_name="Fake Sheet",
    ):
        batch = ImportBatch.objects.create(
            statement_date=statement_date or self.statement_date,
            source_filename="fake-workbook.xlsx",
            file_sha256="c" * 64,
            imported_by=self.user,
            is_active=active,
            sheet_count=1,
            line_count=1,
            shipment_count=1,
        )
        ImportBatch.objects.filter(pk=batch.pk).update(
            imported_at=imported_at or self.default_imported_at
        )
        batch.refresh_from_db()
        ImportSheet.objects.create(
            batch=batch, name=sheet_name, position=0, line_count=1, shipment_count=1
        )
        return batch

    def add_shipment(
        self, batch, number, *, truck="TRUCK-DEMO", source_row=2, source_sheet="Fake Sheet"
    ):
        shipment = Shipment.objects.create(batch=batch, shipment_no=number)
        ShipmentLine.objects.create(
            shipment=shipment,
            source_sheet=source_sheet,
            source_row=source_row,
            truck_code=truck,
            delivery_no=92001 + number,
            customer_name="Demo Customer",
            material_code="1030HDC",
            pc=2,
        )
        return shipment

    def test_export_requires_login(self):
        self.client.logout()

        response = self.client.get(self.export_url)

        self.assertRedirects(response, f"/accounts/login/?next={self.export_url}")

    def test_export_filename_contains_only_the_formatted_export_date(self):
        self.assertEqual(_statement_export_filename(date(2026, 12, 14)), "BANG_KE_14.12.xlsx")

    def test_export_returns_xlsx_for_selected_date_and_sort_order(self):
        batch = self.create_batch()
        self.add_shipment(batch, 92002)
        self.add_shipment(batch, 92001, source_row=3)

        response = self.client.get(
            self.export_url,
            {"date": self.statement_date.isoformat(), "sort": "desc"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        self.assertEqual(
            response["Content-Disposition"],
            'attachment; filename="BANG_KE_10.05.xlsx"',
        )
        workbook = load_workbook(BytesIO(response.content), data_only=False)
        self.assertEqual(workbook.sheetnames, ["Fake Sheet"])
        sheet = workbook["Fake Sheet"]
        self.assertEqual([sheet["C6"].value, sheet["C7"].value], [92002, 92001])

    def test_export_uses_statement_date_for_e3_and_names(self):
        vn_tz = dt_timezone(timedelta(hours=7))
        # Deliberately different from statement_date to confirm imported_at is ignored.
        imported_at = datetime(2026, 12, 18, 10, 0, tzinfo=vn_tz)
        batch_date = date(2026, 12, 20)
        batch = self.create_batch(
            statement_date=batch_date, imported_at=imported_at, sheet_name="hcm"
        )
        ImportSheet.objects.create(
            batch=batch, name="MK", position=1, line_count=2, shipment_count=2
        )
        sheet_numbers = {
            "hcm": (92001, 92002),
            "MK": (92003, 92004),
        }
        for source_sheet, numbers in sheet_numbers.items():
            self.add_shipment(batch, numbers[0], source_sheet=source_sheet)
            self.add_shipment(batch, numbers[1], source_sheet=source_sheet, source_row=3)

        response = self.client.get(
            self.export_url,
            {"date": batch_date.isoformat(), "sort": "desc", "batch": batch.pk},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Disposition"],
            'attachment; filename="BANG_KE_20.12.xlsx"',
        )
        workbook = load_workbook(BytesIO(response.content), data_only=False)
        self.assertEqual(workbook.sheetnames, ["20.12", "20.12MK"])
        for exported_name, numbers in zip(
            ("20.12", "20.12MK"), sheet_numbers.values(), strict=True
        ):
            sheet = workbook[exported_name]
            self.assertEqual(sheet["E3"].value, "NGÀY: 20/12/2026")
            self.assertEqual([sheet["C6"].value, sheet["C7"].value], list(reversed(numbers)))

    def test_hcm_and_mk_sheet_names_share_selected_date_across_utc_boundary(self):
        batch_date = date(2026, 12, 20)
        imported_at = datetime(2026, 12, 19, 17, 30, tzinfo=UTC)
        batch = self.create_batch(
            statement_date=batch_date, imported_at=imported_at, sheet_name="HCM"
        )
        ImportSheet.objects.create(
            batch=batch, name="MK", position=1, line_count=1, shipment_count=1
        )
        self.add_shipment(batch, 92011, source_sheet="HCM")
        self.add_shipment(batch, 92012, source_sheet="MK")

        response = self.client.get(
            self.export_url,
            {"date": batch_date.isoformat(), "batch": batch.pk},
        )

        self.assertEqual(response.status_code, 200)
        workbook = load_workbook(BytesIO(response.content), data_only=False)
        self.assertEqual(workbook.sheetnames, ["20.12", "20.12MK"])

    def test_hcm_and_mk_exports_use_dec_27_dispatch_date_without_extra_day(self):
        dispatch_date = date(2026, 12, 27)
        imported_at = datetime(2026, 12, 26, 12, 0, tzinfo=UTC)  # Dec 26, 19:00 in Saigon
        batch = self.create_batch(
            statement_date=dispatch_date, imported_at=imported_at, sheet_name="HCM"
        )
        ImportSheet.objects.create(
            batch=batch, name="MK", position=1, line_count=1, shipment_count=1
        )
        self.add_shipment(batch, 92031, source_sheet="HCM")
        self.add_shipment(batch, 92032, source_sheet="MK")

        response = self.client.get(
            self.export_url,
            {"date": dispatch_date.isoformat(), "batch": batch.pk},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Disposition"],
            'attachment; filename="BANG_KE_27.12.xlsx"',
        )
        workbook = load_workbook(BytesIO(response.content), data_only=False)
        self.assertEqual(workbook.sheetnames, ["27.12", "27.12MK"])
        self.assertEqual(workbook["27.12"]["E3"].value, "NGÀY: 27/12/2026")
        self.assertEqual(workbook["27.12MK"]["E3"].value, "NGÀY: 27/12/2026")

    def test_dec_28_web_label_and_export_sheet_names_match_header_date(self):
        statement_date = date(2026, 12, 28)
        batch = self.create_batch(statement_date=statement_date, sheet_name="27.12")
        ImportSheet.objects.create(
            batch=batch, name="28.12MK", position=1, line_count=1, shipment_count=1
        )
        self.add_shipment(batch, 93001, source_sheet="27.12")
        self.add_shipment(batch, 93002, source_sheet="28.12MK")

        hcm_page = self.client.get(
            self.statement_url, {"date": statement_date.isoformat(), "batch": batch.pk}
        )
        mk_page = self.client.get(
            self.statement_url,
            {"date": statement_date.isoformat(), "batch": batch.pk, "sheet": 1},
        )
        response = self.client.get(
            self.export_url, {"date": statement_date.isoformat(), "batch": batch.pk}
        )

        self.assertEqual(hcm_page.status_code, 200)
        self.assertIn("data-export-sheet-name", hcm_page.content.decode())
        self.assertIn("28.12", hcm_page.content.decode())
        self.assertIn("NGÀY: 28/12/2026", hcm_page.content.decode())
        self.assertEqual(mk_page.status_code, 200)
        self.assertIn("28.12MK", mk_page.content.decode())
        self.assertIn("NGÀY: 28/12/2026", mk_page.content.decode())

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Disposition"], 'attachment; filename="BANG_KE_28.12.xlsx"'
        )
        workbook = load_workbook(BytesIO(response.content), data_only=False)
        self.assertEqual(workbook.sheetnames, ["28.12", "28.12MK"])
        self.assertEqual(workbook["28.12"]["E3"].value, "NGÀY: 28/12/2026")
        self.assertEqual(workbook["28.12MK"]["E3"].value, "NGÀY: 28/12/2026")

    def test_sheets_from_batches_with_different_statement_dates_are_not_combined(self):
        hcm_batch = self.create_batch(statement_date=date(2026, 12, 20), sheet_name="HCM")
        self.add_shipment(hcm_batch, 92021, source_sheet="HCM")
        mk_batch = self.create_batch(statement_date=date(2026, 12, 21), sheet_name="MK")
        self.add_shipment(mk_batch, 92022, source_sheet="MK")

        response = self.client.get(
            self.export_url,
            {"date": hcm_batch.statement_date.isoformat(), "batch": hcm_batch.pk},
        )
        wrong_date_batch = self.client.get(
            self.export_url,
            {"date": hcm_batch.statement_date.isoformat(), "batch": mk_batch.pk},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            load_workbook(BytesIO(response.content), data_only=False).sheetnames,
            ["20.12"],
        )
        self.assertEqual(wrong_date_batch.status_code, 404)

    def test_dec_31_evening_dispatch_date_exports_as_jan_first(self):
        dispatch_date = date(2027, 1, 1)
        imported_at = datetime(2026, 12, 31, 12, 0, tzinfo=UTC)  # Dec 31, 19:00 in Saigon
        batch = self.create_batch(
            statement_date=dispatch_date, imported_at=imported_at, sheet_name="hcm"
        )
        self.add_shipment(batch, 92010, source_sheet="hcm")

        response = self.client.get(
            self.export_url, {"date": dispatch_date.isoformat(), "batch": batch.pk}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Disposition"],
            'attachment; filename="BANG_KE_01.01.xlsx"',
        )
        workbook = load_workbook(BytesIO(response.content), data_only=False)
        self.assertEqual(workbook.sheetnames, ["01.01"])
        self.assertEqual(workbook["01.01"]["E3"].value, "NGÀY: 01/01/2027")

    def test_explicit_sheet_parameter_keeps_single_sheet_export_with_mapped_title(self):
        batch = self.create_batch(statement_date=date(2026, 12, 20), sheet_name="hcm")
        self.add_shipment(batch, 92001, source_sheet="hcm")

        response = self.client.get(
            self.export_url,
            {"date": batch.statement_date.isoformat(), "batch": batch.pk, "sheet": 0},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Disposition"],
            'attachment; filename="BANG_KE_20.12.xlsx"',
        )
        workbook = load_workbook(BytesIO(response.content), data_only=False)
        self.assertEqual(workbook.sheetnames, ["20.12"])
        self.assertNotIn("BẢNG KÊ", workbook.sheetnames)
        self.assertEqual(workbook["20.12"]["E3"].value, "NGÀY: 20/12/2026")

    def test_statement_page_no_longer_shows_saturday_reminder(self):
        saturday = date(2026, 12, 12)
        batch = self.create_batch(statement_date=saturday)
        self.add_shipment(batch, 92002)

        full_page = self.client.get(self.statement_url, {"date": saturday.isoformat()})
        self.assertNotContains(full_page, "is a Saturday")
        self.assertNotContains(full_page, 'id="statement-export-reminder"')
        self.assertContains(full_page, 'id="statement-export"')

        htmx_page = self.client.get(
            self.statement_url,
            {"date": saturday.isoformat()},
            HTTP_HX_REQUEST="true",
        )
        self.assertContains(htmx_page, 'id="statement-export" hx-swap-oob="true"')
        self.assertNotContains(htmx_page, "is a Saturday")
        self.assertNotContains(htmx_page, 'id="statement-export-reminder"')

    def test_invalid_date_returns_400_and_missing_or_empty_batch_returns_404(self):
        invalid = self.client.get(self.export_url, {"date": "not-a-date"})
        missing = self.client.get(self.export_url, {"date": self.statement_date.isoformat()})
        empty_batch = self.create_batch()
        empty = self.client.get(
            self.export_url,
            {"date": empty_batch.statement_date.isoformat()},
        )

        self.assertEqual(invalid.status_code, 400)
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(empty.status_code, 404)

    def test_export_ignores_inactive_batches(self):
        inactive_batch = self.create_batch(active=False)
        self.add_shipment(inactive_batch, 92001)

        response = self.client.get(self.export_url, {"date": self.statement_date.isoformat()})

        self.assertEqual(response.status_code, 404)

    def test_export_rejects_malformed_or_foreign_batch_ids(self):
        foreign_user = get_user_model().objects.create_user(username="foreign-export-user")
        foreign_batch = ImportBatch.objects.create(
            statement_date=self.statement_date,
            source_filename="foreign.xlsx",
            file_sha256="f" * 64,
            imported_by=foreign_user,
            sheet_count=1,
            line_count=1,
            shipment_count=1,
        )
        ImportSheet.objects.create(
            batch=foreign_batch, name="Fake Sheet", position=0, line_count=1, shipment_count=1
        )
        foreign_shipment = Shipment.objects.create(batch=foreign_batch, shipment_no=92003)
        ShipmentLine.objects.create(
            shipment=foreign_shipment,
            source_sheet="Fake Sheet",
            source_row=2,
            truck_code="OTHER-TRUCK",
            delivery_no=92004,
            customer_name="Other User",
            material_code="1030HDC",
            pc=1,
        )

        for batch_id in ("abc", str(foreign_batch.pk)):
            with self.subTest(batch_id=batch_id):
                response = self.client.get(
                    self.export_url,
                    {"date": self.statement_date.isoformat(), "batch": batch_id},
                )

                self.assertEqual(response.status_code, 404)

    def test_export_link_state_and_oob_update_follow_statement_filters(self):
        batch = self.create_batch()
        self.add_shipment(batch, 92001)

        full_page = self.client.get(
            self.statement_url,
            {"date": batch.statement_date.isoformat(), "sort": "desc"},
        )
        self.assertContains(full_page, 'id="statement-export"')
        self.assertContains(
            full_page,
            f"{self.export_url}?date={batch.statement_date:%Y-%m-%d}&amp;sort=desc",
        )
        self.assertContains(
            full_page,
            f"{self.export_url}?date={batch.statement_date:%Y-%m-%d}&amp;sort=desc&amp;batch={batch.pk}&amp;sheet=0",
        )
        self.assertContains(full_page, "Export all sheets")
        self.assertContains(full_page, "Export this sheet")
        self.assertNotContains(full_page, "hx-swap-oob")

        htmx_response = self.client.get(
            self.statement_url,
            {"date": batch.statement_date.isoformat(), "sort": "desc"},
            HTTP_HX_REQUEST="true",
        )
        self.assertContains(htmx_response, 'id="statement-export" hx-swap-oob="true"')
        self.assertContains(
            htmx_response,
            f"{self.export_url}?date={batch.statement_date:%Y-%m-%d}&amp;sort=desc",
        )

        no_data = self.client.get(self.statement_url, {"date": "2026-05-11"})
        self.assertContains(no_data, 'aria-disabled="true"')
        self.assertNotContains(no_data, f'href="{self.export_url}')

        invalid_htmx = self.client.get(
            self.statement_url,
            {"date": "not-a-date"},
            HTTP_HX_REQUEST="true",
        )
        self.assertContains(
            invalid_htmx,
            'id="statement-export" hx-swap-oob="true"',
            status_code=400,
        )
        self.assertContains(invalid_htmx, 'aria-disabled="true"', status_code=400)

    def test_import_store_statement_and_export_preserve_thu_duc_end_to_end(self):
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "HCM"
        sheet.append(["Truck", "Shipment", "Delivery", "Material", "PC", "Name ship"])
        sheet.append(["50H 75556", 93001, 71001, "1030HDC", 2, "Demo A"])
        sheet.append(["50H 76984_NN 8PL", 93002, 71002, "1030HDC", 3, "Demo B"])
        sheet.append(["51C 41360_NN 22PL", 93003, 71003, "1030HDC", 1, "Demo C"])
        sheet.append(["51D 05289_ NN 16PL", 93004, 71004, "1030HDC", 4, "Demo D"])
        stream = BytesIO()
        workbook.save(stream)
        stream.seek(0)

        parsed = parse_shipment_workbook(stream)
        self.assertTrue(parsed.is_valid)
        self.assertEqual(
            [row.values[0] for row in parsed.sheets[0].preview_rows],
            ["50H 75556", "50H 76984", "51C 41360", "51D 05289"],
        )

        batch, _ = store_shipment_import(
            result=parsed,
            statement_date=self.statement_date,
            source_filename="e2e-thu-duc.xlsx",
            file_sha256="e" * 64,
            user=self.user,
        )
        saved_trucks = list(
            ShipmentLine.objects.filter(shipment__batch=batch)
            .order_by("shipment__shipment_no")
            .values_list("truck_code", flat=True)
        )
        self.assertEqual(
            saved_trucks,
            ["50H 75556", "50H 76984_NN 8PL", "51C 41360_NN 22PL", "51D 05289_ NN 16PL"],
        )

        statement_page = self.client.get(
            self.statement_url, {"date": self.statement_date.isoformat(), "batch": batch.pk}
        )
        for display_truck in ("50H 75556", "50H 76984", "51C 41360", "51D 05289"):
            self.assertContains(statement_page, display_truck)
        self.assertNotContains(statement_page, "_NN")
        self.assertNotContains(statement_page, "8PL")
        self.assertNotContains(statement_page, "22PL")
        self.assertNotContains(statement_page, "16PL")

        response = self.client.get(
            self.export_url, {"date": self.statement_date.isoformat(), "batch": batch.pk}
        )
        self.assertEqual(response.status_code, 200)
        exported_workbook = load_workbook(BytesIO(response.content), data_only=False)
        exported_sheet = exported_workbook[exported_workbook.sheetnames[0]]
        self.assertEqual(exported_sheet["A6"].value, "50H 75556")
        self.assertEqual(exported_sheet["B6"].value, "Thủ Đức")
        self.assertEqual(exported_sheet["A7"].value, "50H 76984")
        self.assertFalse(exported_sheet["B7"].value)
        self.assertEqual(exported_sheet["A8"].value, "51C 41360")
        self.assertFalse(exported_sheet["B8"].value)
        self.assertEqual(exported_sheet["A9"].value, "51D 05289")
        self.assertFalse(exported_sheet["B9"].value)

    def test_export_repeats_truck_and_thu_duc_label_for_each_shipment(self):
        workbook = Workbook()
        source = workbook.active
        source.title = "HCM"
        source.append(["Truck", "Shipment", "Delivery", "Material", "PC", "Name ship"])
        source.append(["50H 75556", 93010, 71110, "1030HDC", 2, "Demo A"])
        source.append(["50H 75556", 93011, 71111, "1030HDC", 3, "Demo B"])
        source.append(["51D 05289_ NN 16PL", 93012, 71112, "514", 1, "Demo C"])
        stream = BytesIO()
        workbook.save(stream)
        stream.seek(0)
        parsed = parse_shipment_workbook(stream)
        batch, _ = store_shipment_import(
            result=parsed,
            statement_date=self.statement_date,
            source_filename="fake-trucks.xlsx",
            file_sha256="d" * 64,
            user=self.user,
        )

        response = self.client.get(
            self.export_url,
            {"date": self.statement_date.isoformat(), "batch": batch.pk},
        )

        self.assertEqual(response.status_code, 200)
        sheet = load_workbook(BytesIO(response.content), data_only=False)["10.05"]
        self.assertEqual(
            [sheet[f"A{row}"].value for row in (6, 7, 8)],
            [
                "50H 75556",
                "50H 75556",
                "51D 05289",
            ],
        )
        self.assertEqual(
            [sheet[f"B{row}"].value for row in (6, 7, 8)],
            [
                "Thủ Đức",
                "Thủ Đức",
                None,
            ],
        )
