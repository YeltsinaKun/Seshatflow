"""Tests for Print BB service (synthetic data only)."""

from __future__ import annotations

import tempfile
from pathlib import Path

from django.test import TestCase
from pypdf import PdfWriter

from documents.services.bb_print import (
    BBDelivery,
    clear_bb_cache,
    match_bb_deliveries,
    scan_bb_folder,
)
from documents.services.pdf_text import delivery_from_bb_text


def _write_text_pdf(path: Path, page_texts: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = PdfWriter()
    for text in page_texts:
        writer.add_blank_page(width=595, height=842)
        page = writer.pages[-1]
        page.merge_page(_overlay_text_page(text))
    with path.open("wb") as handle:
        writer.write(handle)


def _overlay_text_page(text: str):
    from pypdf.generic import ContentStream, DecodedStreamObject, DictionaryObject, NameObject

    writer = PdfWriter()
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
    stream.set_data(f"BT /F1 12 Tf 72 720 Td ({safe}) Tj ET".encode("latin-1", errors="replace"))
    page[NameObject("/Contents")] = writer._add_object(ContentStream(stream, writer))
    return page


class BBServiceTests(TestCase):
    def setUp(self):
        clear_bb_cache()

    def test_scan_bb_folder_extracts_so_giao_nhan(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(
                root / "BBGH.pdf",
                ["Cho hoa don so: 168185   Ky hieu: 1K26TGA   So giao nhan: 1226257683"],
            )
            _write_text_pdf(root / "other.pdf", ["Khong co so giao nhan"])
            (root / "notapdf.txt").write_text("hello")

            files = scan_bb_folder(tmp)
            names = {f.name: f for f in files}
            self.assertEqual(names["BBGH.pdf"].delivery, "1226257683")
            self.assertEqual(names["other.pdf"].delivery, None)
            self.assertEqual(names["other.pdf"].error, "")
            self.assertEqual(len(files), 2)

    def test_scan_bb_folder_skips_subdirectories(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sub = root / "sub"
            sub.mkdir()
            _write_text_pdf(sub / "nested.pdf", ["So giao nhan: 1226257683"])
            _write_text_pdf(root / "top.pdf", ["So giao nhan: 9999999999"])

            files = scan_bb_folder(tmp)
            self.assertEqual([f.name for f in files], ["top.pdf"])

    def test_scan_bb_folder_rejects_traversal(self):
        with self.assertRaises(ValueError):
            scan_bb_folder("C:/tmp/../secret")

    def test_match_bb_deliveries_found_and_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "BBGH.pdf", ["So giao nhan: 1226257683"])
            files = scan_bb_folder(tmp)

            deliveries = [
                BBDelivery(1, "HCM", "1226257683", "VINMART+", "", "", ""),
                BBDelivery(2, "HCM", "1226257684", "MESA", "", "", ""),
            ]
            report = match_bb_deliveries(deliveries, files)

            self.assertEqual(report.found_count, 1)
            self.assertEqual(report.missing_count, 1)
            self.assertEqual(report.rows[0].status, "found")
            self.assertEqual(report.rows[0].bb_file, "BBGH.pdf")
            self.assertEqual(report.rows[1].status, "missing")

    def test_match_bb_deliveries_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "a.pdf", ["So giao nhan: 1226257683"])
            _write_text_pdf(root / "b.pdf", ["So giao nhan: 1226257683"])
            files = scan_bb_folder(tmp)

            deliveries = [BBDelivery(1, "HCM", "1226257683", "VINMART+", "", "", "")]
            report = match_bb_deliveries(deliveries, files)

            self.assertEqual(report.duplicate_count, 1)
            self.assertEqual(report.rows[0].status, "duplicate")
            self.assertIn("Trùng", report.rows[0].warning)

    def test_unrecognized_bb_files_do_not_add_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "bad.pdf", ["Khong co so giao nhan"])
            _write_text_pdf(root / "matched.pdf", ["So giao nhan: 1226257683"])
            (root / "broken.pdf").write_bytes(b"not a pdf")
            files = scan_bb_folder(tmp)

            deliveries = [BBDelivery(1, "HCM", "1226257683", "VINMART+", "", "", "")]
            report = match_bb_deliveries(deliveries, files)

            self.assertEqual(len(report.rows), 1)
            self.assertEqual(report.rows[0].delivery, "1226257683")
            self.assertEqual(report.rows[0].status, "found")

    def test_bb_text_cache_reused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_text_pdf(root / "cached.pdf", ["So giao nhan: 1226257683"])
            f1 = scan_bb_folder(tmp)[0]
            f2 = scan_bb_folder(tmp)[0]
            self.assertEqual(f1.delivery, f2.delivery)
            self.assertEqual(f1.delivery, "1226257683")

    def test_delivery_from_bb_text_has_diacritics(self):
        self.assertEqual(delivery_from_bb_text("Số giao nhận: 1226257683"), "1226257683")
        self.assertEqual(delivery_from_bb_text("So giao nhan: 9999999999"), "9999999999")
        self.assertIsNone(delivery_from_bb_text("Khong co so giao nhan"))
