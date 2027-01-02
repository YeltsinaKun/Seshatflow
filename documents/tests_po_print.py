"""Tests for Print PO service and views (synthetic data only)."""

from __future__ import annotations

import io
import json
import re
import tempfile
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import RequestFactory, TestCase
from django.urls import reverse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from pypdf import PageObject, PdfReader, PdfWriter
from pypdf.errors import PdfReadError
from pypdf.generic import ContentStream, DecodedStreamObject, DictionaryObject, NameObject

from documents.po_print_views import print_po_browse_folder
from documents.services.pdf_text import clear_pdf_text_cache
from documents.services.po_print import (
    clear_vin_cache,
    compute_lookup_key,
    extract_filename_digit_candidates,
    match_other_pdf_by_key,
    match_po_deliveries,
    merge_po_pdf,
    order_po_rows,
    po_page_count,
    read_colored_deliveries,
    scan_po_folder,
    validate_folder_path,
)


def _write_text_pdf(path: Path, page_texts: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = PdfWriter()
    for text in page_texts:
        page = writer.add_blank_page(width=595, height=842)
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
        safe = text.replace("(", "").replace(")", "").replace("\\", "")
        stream = DecodedStreamObject()
        stream.set_data(
            f"BT /F1 12 Tf 72 720 Td ({safe}) Tj ET".encode("latin-1", errors="replace")
        )
        page[NameObject("/Contents")] = writer._add_object(ContentStream(stream, writer))
    with path.open("wb") as handle:
        writer.write(handle)


def _build_order_xlsx(rows_by_sheet: dict[str, list[tuple]]) -> bytes:
    """Build synthetic rows with optional Street and District columns; style colors Delivery."""
    wb = Workbook()
    first = True
    for sheet_name, rows in rows_by_sheet.items():
        if first:
            ws = wb.active
            ws.title = sheet_name
            first = False
        else:
            ws = wb.create_sheet(title=sheet_name)
        has_district = any(len(row) == 7 for row in rows)
        ws.append(
            ["Delivery", "Name ship", "Street", "District", "PO", "Shipment"]
            if has_district
            else ["Delivery", "Name ship", "Street", "PO", "Shipment"]
        )
        for row_idx, row in enumerate(rows, start=2):
            if len(row) == 7:
                deliv, customer, street, district, po, shipment, style = row
                values = [deliv, customer, street, district, po, shipment]
            elif len(row) == 6:
                deliv, customer, street, po, shipment, style = row
                values = [deliv, customer, street, po, shipment]
            else:
                deliv, customer, po, shipment, style = row
                street = ""
                values = [deliv, customer, street, po, shipment]
            ws.append(values)
            cell = ws.cell(row=row_idx, column=1)
            if style == "red":
                cell.font = Font(color="FF0000")
            elif style == "yellow":
                cell.fill = PatternFill(fill_type="solid", start_color="FFFF00", end_color="FFFF00")
            elif style == "both":
                cell.font = Font(color="FF0000")
                cell.fill = PatternFill(fill_type="solid", start_color="FFFF00", end_color="FFFF00")
    buf = io.BytesIO()
    wb.save(buf)
    wb.close()
    return buf.getvalue()


class PrintPOKeyTests(TestCase):
    def test_lookup_keys(self):
        self.assertEqual(
            compute_lookup_key("NOTIEN-2003817-4204586846", "VINMART LA")[0], "4204586846"
        )
        self.assertEqual(compute_lookup_key("...P-005665005", "SATRA")[0], "5005")
        self.assertEqual(compute_lookup_key("...P-005669709", "SATRA CU CHI")[0], "9709")
        self.assertEqual(
            compute_lookup_key("NOTIEN-2651061133764-ANLAC", "BIG C AN LAC")[0], "3764"
        )
        self.assertEqual(
            compute_lookup_key("NOTIEN-2651061134070-ANLAC", "BIG C AN LAC")[0], "4070"
        )
        self.assertEqual(compute_lookup_key("GO-PO-26122986", "GO CAI LAY")[0], "2986")
        self.assertEqual(
            compute_lookup_key("NOTIEN07000PO2612260895   B.TRETET", "BHX BEN TRE")[0], "0895"
        )
        self.assertEqual(
            compute_lookup_key("NOTIEN07000PO2612267789   B.TRETET", "BHX BEN TRE")[0], "7789"
        )

    def test_manual_and_mega_keys(self):
        key, is_vin, is_mega, err = compute_lookup_key("notien", "KICHI-KICHI")
        self.assertEqual(key, "")
        self.assertFalse(is_vin)
        self.assertFalse(is_mega)
        self.assertTrue(bool(err))

        key, is_vin, is_mega, err = compute_lookup_key("123456", "MEGA MARKET")
        self.assertEqual(key, "")
        self.assertTrue(is_mega)
        self.assertIn("PGH", err)

        key, is_vin, is_mega, err = compute_lookup_key("NOTIEN-12345", "WINMART+")
        self.assertEqual(key, "")
        self.assertTrue(is_vin)
        self.assertTrue(bool(err))


class PrintPOServiceTests(TestCase):
    def setUp(self):
        clear_vin_cache()
        clear_pdf_text_cache()

    def test_filename_matching_excludes_datetime(self):
        cands = extract_filename_digit_candidates("12367150_20261219_070021_105616.pdf")
        self.assertIn("12367150", cands)
        self.assertNotIn("20261219", cands)
        self.assertNotIn("070021", cands)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p1 = root / "12367150_20261219_070021_105616.pdf"
            p2 = root / "102_ANLAC_O00_0350007_2651061133764.pdf"
            _write_text_pdf(p1, ["page 1"])
            _write_text_pdf(p2, ["page 1"])

            self.assertEqual(len(match_other_pdf_by_key("7150", [p1, p2], root)), 1)
            self.assertEqual(len(match_other_pdf_by_key("1219", [p1, p2], root)), 0)
            self.assertEqual(len(match_other_pdf_by_key("0700", [p1, p2], root)), 0)
            matched = match_other_pdf_by_key("3764", [p1, p2], root)
            self.assertEqual(len(matched), 1)
            self.assertEqual(matched[0].name, p2.name)

    def test_path_traversal_rejected(self):
        with self.assertRaises(ValueError):
            validate_folder_path("C:/tmp/../secret")

    def test_excel_reading_dedup_and_skip_rules(self):
        xlsx = _build_order_xlsx(
            {
                "HCM": [
                    ("1226000001", "BIG C AN LAC", "", "NOTIEN-2651061133764-ANLAC", "S1", "red"),
                    ("1226000001", "BIG C AN LAC", "", "NOTIEN-2651061133764-ANLAC", "S1", "red"),
                    ("1226000002", "MESA", "123 Street", "PO-1111", "S1", "yellow"),
                    ("1226000003", "GOLDEN GATE", "", "PO-2222", "S1", "plain"),
                    ("1226000001 Total", "", "", "", "", "red"),
                ],
                "MK": [
                    ("1226000004", "KICHI-KICHI", "", "notien", "S2", "red"),
                    ("1226000005", "MEGA", "", "12367150", "S2", "red"),
                ],
            }
        )
        deliveries = read_colored_deliveries(io.BytesIO(xlsx))
        self.assertEqual(
            [d.delivery for d in deliveries],
            ["1226000001", "1226000002", "1226000004", "1226000005"],
        )
        self.assertEqual([d.sheet for d in deliveries], ["HCM", "HCM", "MK", "MK"])
        self.assertEqual(
            [(d.needs_po, d.needs_bb) for d in deliveries],
            [(True, False), (False, True), (True, False), (True, False)],
        )
        self.assertEqual(deliveries[1].street, "123 Street")

    def test_rejects_file_without_colored_delivery(self):
        xlsx = _build_order_xlsx(
            {
                "HCM": [
                    ("1226000001", "BIG C AN LAC", "", "PO-1111", "S1", "plain"),
                ],
            }
        )
        with self.assertRaises(ValueError) as ctx:
            read_colored_deliveries(io.BytesIO(xlsx))
        self.assertIn("File chưa tô màu", str(ctx.exception))

    def test_reads_any_visible_sheet_with_delivery_column(self):
        xlsx = _build_order_xlsx(
            {
                "29.12": [
                    ("1226000001", "BIG C AN LAC", "", "NOTIEN-2651061133764-ANLAC", "S1", "red"),
                ],
                "29.12MK": [
                    ("1226000002", "MESA", "", "PO-1111", "S1", "yellow"),
                ],
            }
        )
        deliveries = read_colored_deliveries(io.BytesIO(xlsx))
        self.assertEqual([d.delivery for d in deliveries], ["1226000001", "1226000002"])
        self.assertEqual([d.sheet for d in deliveries], ["29.12", "29.12MK"])
        self.assertEqual(
            [(d.needs_po, d.needs_bb) for d in deliveries],
            [(True, False), (False, True)],
        )

    def test_reads_and_normalizes_districts_and_keeps_unknown_group(self):
        xlsx = _build_order_xlsx(
            {
                "HCM": [
                    ("D0", "STORE", "", "  Quận   1 ", "PO-1000", "S1", "plain"),
                    ("D1", "STORE", "", "quận 1", "PO-1111", "S1", "red"),
                    ("D2", "STORE", "", "Quận 2", "PO-2222", "S1", "red"),
                    ("D3", "STORE", "", "", "PO-3333", "S1", "red"),
                    ("D4", "STORE", "", "QUẬN 1", "PO-4444", "S1", "red"),
                ],
            }
        )
        deliveries = read_colored_deliveries(io.BytesIO(xlsx))
        by_delivery = {delivery.delivery: delivery for delivery in deliveries}
        self.assertEqual(by_delivery["D1"].district, "QUẬN 1")
        self.assertEqual(by_delivery["D4"].district_key, by_delivery["D1"].district_key)
        self.assertNotEqual(by_delivery["D2"].district_key, by_delivery["D1"].district_key)
        self.assertEqual(by_delivery["D3"].district, "")
        self.assertEqual(by_delivery["D3"].district_key, "__unknown_district__")
        self.assertLess(by_delivery["D1"].district_order, by_delivery["D2"].district_order)

        legacy_xlsx = _build_order_xlsx({"HCM": [("D5", "STORE", "", "PO-5555", "S1", "red")]})
        legacy_delivery = read_colored_deliveries(io.BytesIO(legacy_xlsx))[0]
        self.assertEqual(legacy_delivery.district, "")
        self.assertEqual(legacy_delivery.district_key, "__unknown_district__")

        workbook = Workbook()
        sheet = workbook.active
        sheet.append(["Delivery", "quẬn", "Name ship", "PO", "Shipment"])
        sheet.append(["D6", "Q.1", "STORE", "PO-6666", "S1"])
        sheet["A2"].font = Font(color="FF0000")
        alias_data = io.BytesIO()
        workbook.save(alias_data)
        workbook.close()
        alias_delivery = read_colored_deliveries(io.BytesIO(alias_data.getvalue()))[0]
        self.assertEqual(alias_delivery.district, "Q.1")

    def test_district_pdf_order_and_divider_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for key in ("1111", "2222", "3333", "4444"):
                _write_text_pdf(root / f"po_{key}.pdf", [f"PO {key}"])
            xlsx = _build_order_xlsx(
                {
                    "HCM": [
                        ("D1", "STORE", "", "Bình Chánh", "PO-1111", "S1", "red"),
                        ("D2", "STORE", "", "Quận 1", "PO-2222", "S1", "red"),
                        ("D3", "STORE", "", "Bình Chánh", "PO-3333", "S1", "red"),
                        ("D4", "STORE", "", "", "PO-4444", "S1", "red"),
                        ("D5", "STORE", "", "Quận 2", "notien", "S1", "red"),
                    ]
                }
            )
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            report = match_po_deliveries(deliveries, scan_po_folder(str(root)), duplex=True)

            file_order = order_po_rows(report.rows)
            district_order = order_po_rows(report.rows, order_mode="district")
            self.assertEqual([row.delivery for row in file_order], ["D1", "D2", "D3", "D4", "D5"])
            self.assertEqual(
                [row.delivery for row in district_order],
                ["D1", "D3", "D2", "D5", "D4"],
            )
            self.assertEqual(po_page_count(district_order, duplex=True), 8)
            self.assertEqual(
                po_page_count(
                    district_order,
                    duplex=True,
                    insert_district_separators=True,
                ),
                14,
            )
            pdf_without_separators, pages_without_separators = merge_po_pdf(
                district_order,
                duplex=True,
            )
            self.assertEqual(pages_without_separators, 8)
            self.assertEqual(len(PdfReader(io.BytesIO(pdf_without_separators)).pages), 8)

            pdf, page_count = merge_po_pdf(
                district_order,
                duplex=True,
                insert_district_separators=True,
            )
            self.assertEqual(page_count, 14)
            pages = PdfReader(io.BytesIO(pdf)).pages
            self.assertIn("BINH CHANH - 2 DELIVERY", pages[0].extract_text())
            self.assertIn("PO 1111", pages[2].extract_text())
            self.assertIn("QUAN 1 - 1 DELIVERY", pages[6].extract_text())
            self.assertIn("PO 2222", pages[8].extract_text())
            self.assertIn("UNCLEAR DISTRICT - 1 DELIVERY", pages[10].extract_text())
            self.assertNotIn("QUAN 2", "\n".join(page.extract_text() for page in pages))

    def test_district_separator_precedes_first_missing_po_marker_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "po_1111.pdf", ["PO 1111"])
            xlsx = _build_order_xlsx(
                {
                    "HCM": [
                        ("D1", "STORE", "", "District One", "PO-1111", "S1", "red"),
                        ("D2", "STORE", "", "District Two", "PO-2222", "S1", "red"),
                    ]
                }
            )
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            report = match_po_deliveries(
                deliveries,
                scan_po_folder(str(root)),
                duplex=True,
            )
            rows = order_po_rows(report.rows, order_mode="district")

            self.assertEqual([row.status for row in rows], ["found", "manual"])
            expected_pages = po_page_count(
                rows,
                duplex=True,
                include_missing_placeholder=True,
                insert_district_separators=True,
            )
            pdf, actual_pages = merge_po_pdf(
                rows,
                duplex=True,
                include_missing_placeholder=True,
                insert_district_separators=True,
            )
            pages = PdfReader(io.BytesIO(pdf)).pages
            page_text = [page.extract_text() or "" for page in pages]

        self.assertEqual(expected_pages, 8)
        self.assertEqual(actual_pages, expected_pages)
        self.assertEqual(len(pages), expected_pages)
        self.assertIn("DISTRICT ONE - 1 DELIVERY", page_text[0])
        self.assertIn("PO 1111", page_text[2])
        self.assertIn("DISTRICT TWO - 0 DELIVERY", page_text[4])
        self.assertIn("THIEU PO - D2", page_text[6])

    def test_raises_when_no_sheet_has_delivery_column(self):
        wb = Workbook()
        ws = wb.active
        ws.title = "29.12"
        ws.append(["Name ship", "Street", "PO", "Shipment"])
        ws.append(["BIG C AN LAC", "", "PO-1111", "S1"])
        buf = io.BytesIO()
        wb.save(buf)
        wb.close()
        with self.assertRaises(ValueError) as ctx:
            read_colored_deliveries(io.BytesIO(buf.getvalue()))
        self.assertIn("Không tìm thấy cột Delivery", str(ctx.exception))

    def test_raises_when_has_column_but_no_colored_cell(self):
        xlsx = _build_order_xlsx(
            {
                "29.12": [
                    ("1226000001", "BIG C AN LAC", "", "PO-1111", "S1", "plain"),
                ],
            }
        )
        with self.assertRaises(ValueError) as ctx:
            read_colored_deliveries(io.BytesIO(xlsx))
        self.assertIn("File chưa tô màu", str(ctx.exception))

    def test_vin_indexing_and_duplex_merge(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            win_plus = root / "19.12 (2)" / "WIN+"
            winmart = root / "19.12 (2)" / "WINMART"
            other_dir = root / "19.1255"

            # PO 1 page, PO 2 pages (page 2 only repeats PO number), PO incomplete (missing page 2)
            _write_text_pdf(
                win_plus / "PO LA 17.12.pdf",
                [
                    "PO No. 4204586846 Trang 1 / 1",
                    "PO No. 4204586847 Trang 1 / 2",
                    "Header 4204586847 Trang 2 / 2",
                    "PO No. 4204586848 Trang 1 / 2",
                ],
            )
            # PO in second file inside WINMART
            _write_text_pdf(
                winmart / "WM+ 18.12.pdf",
                ["PO No. 4204586849 Trang 1 / 1"],
            )
            # Shared Big C PO
            _write_text_pdf(other_dir / "102_ANLAC_O00_0350007_2651061133764.pdf", ["Big C page 1"])

            xlsx = _build_order_xlsx(
                {
                    "HCM": [
                        ("D1", "VINMART LA", "NOTIEN-2003817-4204586846", "S1", "red"),
                        ("D2", "VINMART LA", "NOTIEN-2003817-4204586847", "S1", "red"),
                        ("D3", "VINMART LA", "NOTIEN-2003817-4204586848", "S1", "red"),
                        ("D4", "VINMART LA", "NOTIEN-2003817-4204586849", "S1", "red"),
                        ("D5", "BIG C AN LAC", "NOTIEN-2651061133764-ANLAC", "S1", "red"),
                        ("D6", "BIG C AN LAC", "NOTIEN-2651061133764-ANLAC", "S1", "red"),
                    ]
                }
            )
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(str(root))
            report = match_po_deliveries(deliveries, scan, duplex=True)

            by_deliv = {r.delivery: r for r in report.rows}
            self.assertEqual(by_deliv["D1"].status, "found")
            self.assertEqual(by_deliv["D1"].page_count, 1)
            self.assertEqual(by_deliv["D2"].status, "found")
            self.assertEqual(by_deliv["D2"].page_count, 2)
            self.assertEqual(by_deliv["D3"].status, "manual")
            self.assertIn("Missing Vin PO pages", by_deliv["D3"].reason)
            self.assertEqual(by_deliv["D4"].status, "found")
            self.assertEqual(by_deliv["D5"].status, "found")
            self.assertEqual(by_deliv["D6"].status, "found")

            # Duplex: D1 (1+1=2) + D2 (2) + D4 (1+1=2) + D5 (1+1=2) + D6 (1+1=2) = 10 pages
            pdf_bytes, total_pages = merge_po_pdf(report.rows, duplex=True)
            self.assertEqual(total_pages, 10)
            self.assertEqual(len(PdfReader(io.BytesIO(pdf_bytes)).pages), 10)

            # Non-duplex: 1 + 2 + 1 + 1 + 1 = 6 pages
            pdf_bytes_single, total_single = merge_po_pdf(report.rows, duplex=False)
            self.assertEqual(total_single, 6)
            self.assertEqual(len(PdfReader(io.BytesIO(pdf_bytes_single)).pages), 6)

    def test_yellow_only_delivery_not_po(self):
        with tempfile.TemporaryDirectory() as tmp:
            xlsx = _build_order_xlsx(
                {
                    "HCM": [
                        (
                            "1226000001",
                            "BIG C AN LAC",
                            "",
                            "NOTIEN-2651061133764-ANLAC",
                            "S1",
                            "red",
                        ),
                        ("1226000002", "MESA", "123 Street", "PO-1111", "S1", "yellow"),
                    ],
                }
            )
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(tmp)
            report = match_po_deliveries(deliveries, scan, duplex=True)

            by_deliv = {r.delivery: r for r in report.rows}
            self.assertEqual(by_deliv["1226000002"].status, "bb_only")
            self.assertEqual(by_deliv["1226000002"].source_label, "—")
            self.assertEqual(by_deliv["1226000002"].reason, "")

    def test_merge_po_pdf_skips_yellow_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            xlsx = _build_order_xlsx(
                {
                    "HCM": [
                        (
                            "1226000001",
                            "BIG C AN LAC",
                            "",
                            "NOTIEN-2651061133764-ANLAC",
                            "S1",
                            "red",
                        ),
                        ("1226000002", "MESA", "123 Street", "PO-1111", "S1", "yellow"),
                    ],
                }
            )
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(tmp)
            report = match_po_deliveries(deliveries, scan, duplex=True)
            pdf_bytes, total_pages = merge_po_pdf(report.rows, duplex=True)
            self.assertEqual(total_pages, 0)
            self.assertEqual(len(PdfReader(io.BytesIO(pdf_bytes)).pages), 0)

    def test_aeon_content_search_page_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "aeon_invoice.pdf", ["page 1", "PO 123456"])
            xlsx = _build_order_xlsx({"HCM": [("D1", "AEON STORE", "", "PO-123456", "S1", "red")]})
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(str(root))
            report = match_po_deliveries(deliveries, scan, duplex=True)
            self.assertEqual(report.rows[0].status, "found")
            self.assertEqual(report.rows[0].source_label, "aeon_invoice.pdf")

    def test_content_key_full_group_zero_stripped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "a.pdf", ["so 90182461"])
            _write_text_pdf(root / "b.pdf", ["so 01824610"])
            _write_text_pdf(root / "c.pdf", ["so 182461"])
            xlsx = _build_order_xlsx({"HCM": [("D1", "KHAC HANG", "", "0182461", "S1", "red")]})
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(str(root))
            report = match_po_deliveries(deliveries, scan, duplex=True)
            self.assertEqual(report.rows[0].status, "found")
            self.assertEqual(report.rows[0].source_label, "c.pdf")

    def test_xin_sale_and_xu_ly_tay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            xlsx = _build_order_xlsx(
                {
                    "HCM": [
                        ("D1", "VINMART LA", "", "4204586846", "S1", "red"),
                        ("D2", "JM MART", "", "PO-1234", "S1", "red"),
                        ("D3", "Pizza 4P's", "", "PO-5678", "S1", "red"),
                        ("D4", "SAN HA", "", "PO-9012", "S1", "red"),
                        ("D5", "BIG C AN LAC", "", "PO-3456", "S1", "red"),
                    ]
                }
            )
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(str(root))
            report = match_po_deliveries(deliveries, scan, duplex=True)
            by_deliv = {r.delivery: r for r in report.rows}
            self.assertEqual(by_deliv["D1"].source_label, "Xin sale")
            self.assertEqual(by_deliv["D2"].source_label, "Xin sale")
            self.assertEqual(by_deliv["D3"].source_label, "Xin sale")
            self.assertEqual(by_deliv["D4"].source_label, "Xin sale")
            self.assertEqual(by_deliv["D5"].source_label, "Xử lý tay")

    def test_mega_pgh(self):
        with tempfile.TemporaryDirectory() as tmp:
            xlsx = _build_order_xlsx({"HCM": [("D1", "MEGA", "", "12367150", "S1", "red")]})
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(str(tmp))
            report = match_po_deliveries(deliveries, scan, duplex=True)
            self.assertEqual(report.rows[0].status, "pgh")
            self.assertEqual(report.rows[0].source_label, "PGH")

    def test_colored_routes_red_yellow_both(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "po.pdf", ["PO 2651061133764"])
            xlsx = _build_order_xlsx(
                {
                    "HCM": [
                        ("D1", "BIG C AN LAC", "", "NOTIEN-2651061133764-ANLAC", "S1", "red"),
                        ("D2", "MESA", "", "PO-1111", "S1", "yellow"),
                        ("D3", "SATRA", "", "P-005665005", "S1", "red"),
                    ]
                }
            )
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(str(root))
            report = match_po_deliveries(deliveries, scan, duplex=True)
            by_deliv = {r.delivery: r for r in report.rows}
            self.assertEqual(by_deliv["D1"].status, "found")
            self.assertEqual(by_deliv["D2"].status, "bb_only")
            self.assertEqual(by_deliv["D3"].source_label, "Xử lý tay")

    def test_aeon_partial_pages_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "aeon.pdf", ["page1", "PO 123456", "page3"])
            xlsx = _build_order_xlsx({"HCM": [("D1", "AEON STORE", "", "PO-123456", "S1", "red")]})
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(str(root))
            report = match_po_deliveries(deliveries, scan, duplex=True)
            self.assertEqual(report.rows[0].status, "found")
            self.assertEqual(report.rows[0].pages, [2])
            self.assertIn("Chỉ lấy", report.rows[0].warning)

    def test_multiple_files_content_match_choose(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "a.pdf", ["PO 182461"])
            _write_text_pdf(root / "b.pdf", ["PO 182461"])
            xlsx = _build_order_xlsx({"HCM": [("D1", "KHAC HANG", "", "0182461", "S1", "red")]})
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(str(root))
            report = match_po_deliveries(deliveries, scan, duplex=True)
            self.assertEqual(report.rows[0].status, "choose")
            self.assertEqual(len(report.rows[0].candidates), 2)

    def test_manual_xu_ly_tay_diacritics(self):
        with tempfile.TemporaryDirectory() as tmp:
            xlsx = _build_order_xlsx({"HCM": [("D1", "SATRA", "", "PO-9999", "S1", "red")]})
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(str(tmp))
            report = match_po_deliveries(deliveries, scan, duplex=True)
            self.assertEqual(report.rows[0].status, "manual")
            self.assertEqual(report.rows[0].source_label, "Xử lý tay")

    def test_red_and_yellow_same_cell_both_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "po.pdf", ["PO 2651061133764"])
            xlsx = _build_order_xlsx(
                {
                    "HCM": [
                        ("D1", "BIG C AN LAC", "", "NOTIEN-2651061133764-ANLAC", "S1", "both"),
                        ("D2", "MESA", "", "PO-1111", "S1", "yellow"),
                    ]
                }
            )
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            self.assertEqual(deliveries[0].needs_po, True)
            self.assertEqual(deliveries[0].needs_bb, True)
            self.assertEqual(deliveries[1].needs_po, False)
            self.assertEqual(deliveries[1].needs_bb, True)
            scan = scan_po_folder(str(root))
            report = match_po_deliveries(deliveries, scan, duplex=True)
            by_deliv = {r.delivery: r for r in report.rows}
            self.assertEqual(by_deliv["D1"].status, "found")
            self.assertEqual(by_deliv["D2"].status, "bb_only")

    def test_aeon_selected_choice_applies(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "a.pdf", ["page1", "PO 123456", "page3"])
            _write_text_pdf(root / "b.pdf", ["PO 123456", "page2"])
            xlsx = _build_order_xlsx({"HCM": [("D1", "AEON STORE", "", "PO-123456", "S1", "red")]})
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(str(root))
            chosen = str((root / "b.pdf").resolve())
            report = match_po_deliveries(
                deliveries, scan, duplex=True, selected_choices={"D1": chosen}
            )
            self.assertEqual(report.rows[0].status, "found")
            self.assertEqual(report.rows[0].source_label, "b.pdf")
            self.assertEqual(report.rows[0].pages, [1])

    def test_fallback_selected_choice_applies(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "a.pdf", ["PO 182461"])
            _write_text_pdf(root / "b.pdf", ["PO 182461"])
            xlsx = _build_order_xlsx({"HCM": [("D1", "KHAC HANG", "", "0182461", "S1", "red")]})
            deliveries = read_colored_deliveries(io.BytesIO(xlsx))
            scan = scan_po_folder(str(root))
            chosen = str((root / "b.pdf").resolve())
            report = match_po_deliveries(
                deliveries, scan, duplex=True, selected_choices={"D1": chosen}
            )
            self.assertEqual(report.rows[0].status, "found")
            self.assertEqual(report.rows[0].source_label, "b.pdf")
            self.assertEqual(report.rows[0].pages, [1])


class PrintPOViewTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="staff_po",
            password="pw",  # noqa: S106
        )

    def test_requires_login(self):
        resp = self.client.get(reverse("documents:print_po"))
        self.assertEqual(resp.status_code, 302)

    def test_sidebar_contains_print_po_above_statement(self):
        self.client.force_login(self.user)
        resp = self.client.get(reverse("documents:print_po"))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode("utf-8")
        self.assertIn("Print Documents", html)
        self.assertIn('id="order_file"', html)
        self.assertIn('name="order_file"', html)
        self.assertIn('accept=".xlsx"', html)
        self.assertIn('class="sr-only file-picker__input"', html)
        self.assertIn('for="order_file">Choose file</label>', html)
        self.assertIn('data-empty-text="No file selected"', html)
        self.assertIn("js/file-picker.js", html)
        self.assertIn('aria-current="page"', html)
        self.assertIn('class="btn btn-primary ml-auto"', html)
        self.assertLess(html.index("Print Documents"), html.index("data-statement-nav"))

    def test_hx_request_returns_results_partial(self):
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "po.pdf", ["PO 2651061133764"])
            xlsx_bytes = _build_order_xlsx(
                {
                    "HCM": [
                        ("D1", "BIG C AN LAC", "", "NOTIEN-2651061133764-ANLAC", "S1", "red"),
                    ]
                }
            )
            upload = SimpleUploadedFile(
                "Don_21.12.xlsx",
                xlsx_bytes,
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            resp = self.client.post(
                reverse("documents:print_po"),
                {"order_file": upload, "folder_path": str(root)},
                HTTP_HX_REQUEST="true",
            )
            self.assertEqual(resp.status_code, 200)
            self.assertIn("report_po", resp.context)
            self.assertTrue(resp.context["duplex"])
            self.assertEqual(resp.context["report_po"].total_pages, 2)
            self.assertContains(resp, "D1")
            self.assertNotIn("<html", resp.content.decode("utf-8"))

            full_response = self.client.post(
                reverse("documents:print_po"),
                {
                    "order_file": SimpleUploadedFile(
                        "Don_21.12.xlsx",
                        xlsx_bytes,
                        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    ),
                    "folder_path": str(root),
                },
            )
            self.assertEqual(full_response.status_code, 200)
            self.assertContains(full_response, 'class="btn btn-secondary ml-auto"')
            self.assertContains(full_response, 'class="btn btn-primary"')

    def test_hx_request_without_file_returns_partial_not_full_html(self):
        self.client.force_login(self.user)
        resp = self.client.post(
            reverse("documents:print_po"),
            {"folder_path": str(tempfile.mkdtemp()), "duplex": "on"},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn("report_po", resp.context)
        self.assertNotIn("<html", resp.content.decode("utf-8"))

    def test_invalid_po_and_bb_folders_show_short_errors(self):
        self.client.force_login(self.user)
        missing_po = str(Path(tempfile.gettempdir()) / "missing-po-folder")
        missing_bb = str(Path(tempfile.gettempdir()) / "missing-bb-folder")
        xlsx_bytes = _build_order_xlsx(
            {
                "HCM": [
                    (
                        "1226000001",
                        "BIG C AN LAC",
                        "",
                        "NOTIEN-2651061133764-ANLAC",
                        "S1",
                        "red",
                    ),
                ]
            }
        )
        upload = SimpleUploadedFile(
            "Don_21.12.xlsx",
            xlsx_bytes,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

        resp = self.client.post(
            reverse("documents:print_po"),
            {
                "order_file": upload,
                "folder_path": missing_po,
                "bb_folder_path": missing_bb,
                "bb_enabled": "on",
                "duplex": "on",
            },
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(resp.status_code, 200)
        self.assertIn("PO folder:", resp.context["error"])
        self.assertIn("BB folder:", resp.context["error"])
        self.assertIn("Folder not found:", resp.context["error"])
        self.assertContains(resp, "PO folder:")
        self.assertContains(resp, "BB folder:")

    def test_pdf_page_read_error_does_not_crash(self):
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "po.pdf", ["PO 2651061133764", "page 2"])
            xlsx_bytes = _build_order_xlsx(
                {
                    "HCM": [
                        ("D1", "BIG C AN LAC", "", "NOTIEN-2651061133764-ANLAC", "S1", "red"),
                    ]
                }
            )
            upload = SimpleUploadedFile(
                "Don_21.12.xlsx",
                xlsx_bytes,
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

            original_extract = PageObject.extract_text

            def fake_extract(self):
                if self.page_number == 1:
                    raise PdfReadError("Unexpected end of stream")
                return original_extract(self)

            with patch.object(PageObject, "extract_text", fake_extract):
                resp = self.client.post(
                    reverse("documents:print_po"),
                    {
                        "order_file": upload,
                        "folder_path": str(root),
                        "duplex": "on",
                    },
                    HTTP_HX_REQUEST="true",
                )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "D1")
        merged = resp.context["merged_rows"]
        self.assertEqual(merged[0]["row"].status, "found")
        self.assertEqual(merged[0]["row"].pages, [1])

    def test_merged_rows_red_and_yellow_shows_bb_file(self):
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "po.pdf", ["PO 2651061133764"])
            _write_text_pdf(root / "bb.pdf", ["So giao nhan: 1226257683"])
            _write_text_pdf(root / "bb2.pdf", ["So giao nhan: 1226257684"])
            _write_text_pdf(root / "unrecognized-bb.pdf", ["No delivery number"])
            xlsx_bytes = _build_order_xlsx(
                {
                    "HCM": [
                        (
                            "1226257683",
                            "BIG C AN LAC",
                            "",
                            "NOTIEN-2651061133764-ANLAC",
                            "S1",
                            "both",
                        ),
                        ("1226257684", "MESA", "", "PO-1111", "S1", "yellow"),
                    ]
                }
            )
            upload = SimpleUploadedFile(
                "Don_21.12.xlsx",
                xlsx_bytes,
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            resp = self.client.post(
                reverse("documents:print_po"),
                {
                    "order_file": upload,
                    "folder_path": str(root),
                    "bb_folder_path": str(root),
                    "bb_enabled": "on",
                    "duplex": "on",
                },
                HTTP_HX_REQUEST="true",
            )
            self.assertEqual(resp.status_code, 200)
            merged = resp.context["merged_rows"]
            by_deliv = {item["row"].delivery: item for item in merged}
            self.assertEqual(by_deliv["1226257683"]["row"].status, "found")
            self.assertIsNotNone(by_deliv["1226257683"]["bb_row"])
            self.assertEqual(by_deliv["1226257683"]["bb_row"].bb_file, "bb.pdf")
            self.assertEqual(by_deliv["1226257684"]["row"].status, "bb_only")
            self.assertEqual(by_deliv["1226257684"]["bb_row"].bb_file, "bb2.pdf")
            self.assertEqual(len(resp.context["report_bb"].rows), 2)
            html = resp.content.decode("utf-8")
            self.assertIn("data-po-toolbar", html)
            self.assertIn("data-status-tabs", html)
            self.assertIn("data-po-search", html)
            self.assertIn('data-status-filter="found"', html)
            self.assertIn("data-copy-po", html)
            self.assertIn("data-status-cell", html)
            self.assertIn('<th class="px-2 py-2.5">District</th>', html)
            self.assertIn('data-downloaded-time-template="true">Downloaded __TIME__', html)
            self.assertNotIn('<th class="px-2 py-2.5">PO</th>', html)
            self.assertNotIn("unrecognized-bb.pdf", html)
            self.assertRegex(html, r'title="po\.pdf[^"]*1 page')
            self.assertIn('data-stat="matched">1</span>', html)
            self.assertIn("data-download-button", html)

    def test_no_po_match_keeps_download_button_enabled_and_names_missing_file(self):
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as tmp:
            xlsx_bytes = _build_order_xlsx(
                {"HCM": [("D1", "BIG C AN LAC", "", "NOTIEN-2651061133764-ANLAC", "S1", "red")]}
            )
            upload = SimpleUploadedFile(
                "Don_21.12.xlsx",
                xlsx_bytes,
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            response = self.client.post(
                reverse("documents:print_po"),
                {"order_file": upload, "folder_path": tmp, "export_order_mode": "district"},
                HTTP_HX_REQUEST="true",
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["report_po"].manual_count, 1)
        html = response.content.decode("utf-8")
        self.assertIn("No PO file", html)
        self.assertIn('data-order-mode="district" aria-pressed="true"', html)
        self.assertIn('<th class="px-2 py-2.5">District</th>', html)
        self.assertIn("data-download-button", html)
        self.assertNotRegex(html, r"data-download-button[^>]*disabled")

    def test_upload_without_folder_shows_all_rows(self):
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory():
            xlsx_bytes = _build_order_xlsx(
                {
                    "HCM": [
                        (
                            "1226000001",
                            "BIG C AN LAC",
                            "",
                            "NOTIEN-2651061133764-ANLAC",
                            "S1",
                            "red",
                        ),
                        ("1226000002", "MESA", "", "PO-1111", "S1", "yellow"),
                    ],
                }
            )
            upload = SimpleUploadedFile(
                "Don_21.12.xlsx",
                xlsx_bytes,
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            resp = self.client.post(
                reverse("documents:print_po"),
                {"order_file": upload, "duplex": "on"},
                HTTP_HX_REQUEST="true",
            )
        self.assertEqual(resp.status_code, 200)
        merged = resp.context["merged_rows"]
        self.assertEqual(len(merged), 2)
        by_deliv = {item["row"].delivery: item for item in merged}
        self.assertEqual(by_deliv["1226000001"]["row"].status, "pending")
        self.assertIsNone(by_deliv["1226000001"]["bb_row"])
        self.assertEqual(by_deliv["1226000002"]["row"].status, "pending")
        self.assertIsNone(by_deliv["1226000002"]["bb_row"])
        self.assertNotContains(resp, '<th class="px-2 py-2.5">BB</th>')
        self.assertNotIn("<html", resp.content.decode("utf-8"))

    def test_bb_toggle_off_does_not_scan_bb(self):
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "bb.pdf", ["So giao nhan: 1226000002"])
            xlsx_bytes = _build_order_xlsx(
                {
                    "HCM": [
                        (
                            "1226000001",
                            "BIG C AN LAC",
                            "",
                            "NOTIEN-2651061133764-ANLAC",
                            "S1",
                            "red",
                        ),
                        ("1226000002", "MESA", "", "PO-1111", "S1", "yellow"),
                    ],
                }
            )
            upload = SimpleUploadedFile(
                "Don_21.12.xlsx",
                xlsx_bytes,
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            resp = self.client.post(
                reverse("documents:print_po"),
                {
                    "order_file": upload,
                    "bb_folder_path": str(root),
                    # bb_enabled NOT sent => OFF
                    "duplex": "on",
                },
                HTTP_HX_REQUEST="true",
            )
        self.assertEqual(resp.status_code, 200)
        merged = resp.context["merged_rows"]
        by_deliv = {item["row"].delivery: item for item in merged}
        self.assertEqual(by_deliv["1226000002"]["row"].status, "pending")
        self.assertIsNone(by_deliv["1226000002"]["bb_row"])

    def test_bb_toggle_off_hides_rescan_button_and_folder_input(self):
        self.client.force_login(self.user)
        resp = self.client.get(reverse("documents:print_po"))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode("utf-8")
        # BB folder input hidden (toggle default OFF)
        self.assertIn("md:col-span-2 lg:col-span-1 hidden", html)
        self.assertIn('id="bb_folder_path"', html)
        # Rescan BB button present but hidden
        m = re.search(r'<button[^>]*value="rescan_bb"[^>]*>', html)
        self.assertIsNotNone(m)
        self.assertIn("hidden", m.group(0))

    def test_browse_folder_returns_chosen_path(self):
        factory = RequestFactory()
        request = factory.post(reverse("documents:print_po_browse_folder"))
        request.user = self.user
        request.META["REMOTE_ADDR"] = "127.0.0.1"
        request._dont_enforce_csrf_checks = True
        with patch("documents.po_print_views.subprocess.run") as mock_run:
            mock_run.return_value.stdout = "D:\\PO\\21.12"
            resp = print_po_browse_folder(request)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(json.loads(resp.content)["path"], "D:\\PO\\21.12")
        mock_run.assert_called_once()

    def test_browse_folder_rejects_non_localhost(self):
        factory = RequestFactory()
        request = factory.post(reverse("documents:print_po_browse_folder"))
        request.user = self.user
        request.META["REMOTE_ADDR"] = "203.0.113.5"
        request._dont_enforce_csrf_checks = True
        with patch("documents.po_print_views.subprocess.run") as mock_run:
            resp = print_po_browse_folder(request)
        self.assertEqual(resp.status_code, 403)
        mock_run.assert_not_called()

    def test_post_and_download_pdf(self):
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "102_ANLAC_O00_0350007_2651061133764.pdf", ["Big C PO"])
            xlsx_bytes = _build_order_xlsx(
                {
                    "HCM": [
                        ("D1", "BIG C AN LAC", "NOTIEN-2651061133764-ANLAC", "S1", "red"),
                    ]
                }
            )
            upload = SimpleUploadedFile(
                "Don_21.12.xlsx",
                xlsx_bytes,
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            resp = self.client.post(
                reverse("documents:print_po"),
                {"order_file": upload, "folder_path": str(root), "duplex": "on"},
                HTTP_HX_REQUEST="true",
            )
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, "D1")
            self.assertContains(resp, "Found")

            dl = self.client.post(
                reverse("documents:print_po_download"),
                {"folder_path": str(root), "duplex": "on"},
            )
            self.assertEqual(dl.status_code, 200)
            self.assertEqual(dl["Content-Type"], "application/pdf")
            self.assertIn("PO_21.12.pdf", dl["Content-Disposition"])
            self.assertEqual(len(PdfReader(io.BytesIO(dl.content)).pages), 2)

    def test_download_filters_then_sorts_and_ignores_unselected_choices(self):
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "po_1111.pdf", ["PO 1111"])
            _write_text_pdf(root / "po_2222.pdf", ["PO 2222"])
            _write_text_pdf(root / "po_3333_a.pdf", ["PO 3333 A"])
            _write_text_pdf(root / "po_3333_b.pdf", ["PO 3333 B"])
            xlsx_bytes = _build_order_xlsx(
                {
                    "HCM": [
                        ("D1", "STORE", "", "Quận 1", "PO-1111", "S1", "red"),
                        ("D2", "STORE", "", "Bình Chánh", "PO-2222", "S1", "red"),
                        ("D3", "STORE", "", "Quận 2", "PO-3333", "S1", "red"),
                    ]
                }
            )
            upload = SimpleUploadedFile(
                "Don_21.12.xlsx",
                xlsx_bytes,
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            find_response = self.client.post(
                reverse("documents:print_po"),
                {"order_file": upload, "folder_path": str(root)},
                HTTP_HX_REQUEST="true",
            )
            self.assertEqual(find_response.status_code, 200)
            rows = {
                item["row"].delivery: item["row"] for item in find_response.context["merged_rows"]
            }
            self.assertEqual(rows["D3"].status, "choose")

            response = self.client.post(
                reverse("documents:print_po_download"),
                {
                    "folder_path": str(root),
                    "order_mode": "district",
                    "insert_district_separators": ["off", "on"],
                    "duplex": ["off", "on"],
                    "delivery_filter_active": "on",
                    "delivery_id": ["D2", "UNKNOWN", "D1"],
                },
            )
            self.assertEqual(response.status_code, 200)
            pages = PdfReader(io.BytesIO(response.content)).pages
            self.assertEqual(len(pages), 8)
            self.assertIn("QUAN 1 - 1 DELIVERY", pages[0].extract_text())
            self.assertIn("PO 1111", pages[2].extract_text())
            self.assertIn("BINH CHANH - 1 DELIVERY", pages[4].extract_text())
            self.assertIn("PO 2222", pages[6].extract_text())

    def test_filtered_download_uses_district_filename_only_for_district_filter(self):
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for key in ("1111", "2222", "3333"):
                _write_text_pdf(root / f"po_{key}.pdf", [f"PO {key}"])
            xlsx_bytes = _build_order_xlsx(
                {
                    "HCM": [
                        ("D1", "STORE", "", "Bình Chánh", "PO-1111", "S1", "red"),
                        ("D2", "STORE", "", "Quận 1", "PO-2222", "S1", "red"),
                        ("D3", "STORE", "", "", "PO-3333", "S1", "red"),
                    ]
                }
            )
            upload = SimpleUploadedFile(
                "Don_21.12.xlsx",
                xlsx_bytes,
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            self.client.post(
                reverse("documents:print_po"),
                {"order_file": upload, "folder_path": str(root)},
                HTTP_HX_REQUEST="true",
            )

            base = {
                "folder_path": str(root),
                "delivery_filter_active": "on",
                "district_filter_active": "on",
            }
            responses = [
                self.client.post(
                    reverse("documents:print_po_download"),
                    {**base, "delivery_id": ["D1", "D2"], "district_filter_active": ""},
                ),
                self.client.post(
                    reverse("documents:print_po_download"),
                    {**base, "delivery_id": ["D1"]},
                ),
                self.client.post(
                    reverse("documents:print_po_download"),
                    {**base, "delivery_id": ["D1", "D2"]},
                ),
                self.client.post(
                    reverse("documents:print_po_download"),
                    {**base, "delivery_id": ["D3"]},
                ),
            ]
            self.assertTrue(all(response.status_code == 200 for response in responses))
            filenames = [response["Content-Disposition"] for response in responses]
            self.assertIn("PO_21.12.pdf", filenames[0])
            self.assertIn("PO_21.12_BINH-CHANH.pdf", filenames[1])
            self.assertIn("PO_21.12_2-quan.pdf", filenames[2])
            self.assertIn("PO_21.12_chua-ro-quan.pdf", filenames[3])

    def test_export_preferences_remain_on_session_when_search_form_omits_checks(self):
        self.client.force_login(self.user)
        xlsx_bytes = _build_order_xlsx({"HCM": [("D1", "STORE", "", "PO-1111", "S1", "red")]})
        upload = SimpleUploadedFile(
            "Don_21.12.xlsx",
            xlsx_bytes,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response = self.client.post(
            reverse("documents:print_po"),
            {
                "order_file": upload,
                "export_duplex": "off",
                "export_placeholder": "on",
                "export_order_mode": "district",
                "export_district_separators": "on",
            },
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(self.client.session["print_po_duplex"])
        self.assertTrue(self.client.session["print_po_placeholder"])
        self.assertEqual(self.client.session["print_po_order_mode"], "district")
        self.assertTrue(self.client.session["print_po_district_separators"])

    def test_download_unchosen_returns_400_without_translate_crash(self):
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "a.pdf", ["PO 182461"])
            _write_text_pdf(root / "b.pdf", ["PO 182461"])
            xlsx_bytes = _build_order_xlsx(
                {"HCM": [("D1", "KHAC HANG", "", "0182461", "S1", "red")]}
            )
            upload = SimpleUploadedFile(
                "Don_21.12.xlsx",
                xlsx_bytes,
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            self.client.post(
                reverse("documents:print_po"),
                {"order_file": upload, "folder_path": str(root)},
                HTTP_HX_REQUEST="true",
            )
            dl = self.client.post(
                reverse("documents:print_po_download"), {"folder_path": str(root)}
            )
            self.assertEqual(dl.status_code, 400)
            self.assertIn("D1", dl.content.decode("utf-8"))


class PrintPOMissingTests(TestCase):
    def setUp(self):
        clear_vin_cache()
        user = get_user_model().objects.create_user(username="staff_missing")
        self.client.force_login(user)

    def _search(self, root: Path) -> None:
        xlsx = _build_order_xlsx({"HCM": [("D1", "SATRA", "P-005665005", "S1", "red")]})
        response = self.client.post(
            reverse("documents:print_po"),
            {"order_file": SimpleUploadedFile("Don_21.12.xlsx", xlsx), "folder_path": str(root)},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)

    def test_broken_pdf_is_manual_and_gets_placeholder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "PO_225005.pdf").write_bytes(b"not a pdf")
            deliveries = read_colored_deliveries(
                io.BytesIO(
                    _build_order_xlsx({"HCM": [("D1", "SATRA", "P-005665005", "S1", "red")]})
                )
            )
            report = match_po_deliveries(deliveries, scan_po_folder(str(root)))

            self.assertEqual(report.rows[0].status, "manual")
            self.assertIn("PO_225005.pdf", report.rows[0].reason)
            _, pages = merge_po_pdf(report.rows, include_missing_placeholder=True)
            self.assertEqual(pages, 2)

    def test_download_is_blocked_until_file_is_chosen(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "a_225005.pdf", ["A"])
            _write_text_pdf(root / "b_335005.pdf", ["B"])
            self._search(root)
            url = reverse("documents:print_po_download")

            blocked = self.client.post(url, {"folder_path": str(root)})
            self.assertContains(blocked, "D1", status_code=400)

            chosen = str((root / "a_225005.pdf").resolve())
            ok = self.client.post(url, {"folder_path": str(root), "choice_D1": chosen})
            self.assertEqual(ok.status_code, 200)
            self.assertEqual(ok["Content-Type"], "application/pdf")
