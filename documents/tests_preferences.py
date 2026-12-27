from datetime import date
from io import BytesIO
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils.translation import override
from openpyxl import load_workbook

from documents.services.shipment_statement import ShipmentStatement, StatementRow, StatementTotals
from documents.services.shipment_statement_export import build_statement_workbook


class InterfaceLanguagePreferenceTests(TestCase):
    def test_language_cookie_keeps_choice_after_page_reload(self):
        response = self.client.post(
            reverse("set_language"),
            {"language": "vi", "next": reverse("login")},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.cookies["django_language"].value, "vi")
        page = self.client.get(reverse("login"))
        self.assertContains(page, "Đăng nhập vào không gian làm việc")

        response = self.client.post(
            reverse("set_language"),
            {"language": "en", "next": reverse("login")},
        )
        self.assertEqual(response.cookies["django_language"].value, "en")
        self.assertContains(self.client.get(reverse("login")), "Sign in to your workspace")

    def test_theme_preference_is_applied_before_stylesheet_and_persisted_in_browser_script(self):
        page = self.client.get(reverse("login")).content.decode()
        self.assertLess(
            page.index('localStorage.getItem("tms-theme-mode")'), page.index("css/app.css")
        )
        self.assertIn("theme-preferences.js", page)
        self.assertIn('data-theme-toggle="light"', page)
        self.assertIn('data-theme-toggle="dark"', page)
        self.assertNotIn("System</option>", page)

        script_path = Path(__file__).resolve().parent.parent / "static/js/theme-preferences.js"
        script = script_path.read_text(encoding="utf-8")
        self.assertIn('localStorage.getItem("tms-theme-mode")', script)
        self.assertIn('localStorage.setItem("tms-theme-mode", selectedTheme)', script)
        self.assertIn('event.key === "Escape"', script)
        self.assertIn('document.addEventListener("pointerdown"', script)

    def test_language_menu_has_two_flagged_options_and_marks_current_locale(self):
        self.client.cookies["django_language"] = "vi"
        page = self.client.get(reverse("login"))
        self.assertContains(page, 'aria-haspopup="menu"')
        self.assertContains(page, 'aria-checked="false"')
        self.assertContains(page, 'aria-checked="true"')
        self.assertContains(page, "English")
        self.assertContains(page, "Tiếng Việt")

    def test_transportation_workspace_sidebar_label_stays_english_in_vietnamese(self):
        user = get_user_model().objects.create_user(username="demo-user")
        self.client.force_login(user)
        self.client.cookies["django_language"] = "vi"

        page = self.client.get(reverse("documents:shipment_import"))

        self.assertContains(page, "Transportation workspace")
        self.assertNotContains(page, "Không gian vận tải")

    def test_javascript_catalog_translates_labels_for_dynamic_controls(self):
        self.client.cookies["django_language"] = "vi"
        response = self.client.get(reverse("javascript-catalog"))
        self.assertContains(response, r"\u1ea8n m\u1eadt kh\u1ea9u")
        self.assertContains(response, r"M\u1edf r\u1ed9ng thanh b\u00ean")

    def test_excel_content_is_independent_of_interface_language(self):
        statement = ShipmentStatement(
            rows=(
                StatementRow(
                    truck_code="TRUCK-FAKE",
                    shipment_no=123456,
                    invoice_count=2,
                    crate_count=3,
                    pallet_count=4,
                    co2_count=1,
                    customer_names="Fake Customer",
                ),
            ),
            totals=StatementTotals(invoice_count=2, crate_count=3, pallet_count=4, co2_count=1),
        )
        values_by_language = []
        for language in ("en", "vi"):
            with self.subTest(language=language), override(language):
                workbook = load_workbook(
                    BytesIO(build_statement_workbook(statement, date(2026, 12, 27)))
                )
                sheet = workbook.active
                values_by_language.append(
                    (workbook.sheetnames, sheet["B1"].value, sheet["E3"].value, sheet["D8"].value)
                )

        self.assertEqual(values_by_language[0], values_by_language[1])
        self.assertEqual(values_by_language[0][1], "BẢNG KÊ NGÀY")
        self.assertEqual(values_by_language[0][2], "NGÀY: 27/12/2026")
