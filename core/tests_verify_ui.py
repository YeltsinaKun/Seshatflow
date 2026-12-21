import importlib.util
import tempfile
from pathlib import Path
from unittest import skipUnless

from django.test import SimpleTestCase

from scripts.verify_ui import (
    check_templates_for_arbitrary_classes,
    screen_name_for,
)

HAS_PLAYWRIGHT = (
    importlib.util.find_spec("playwright") is not None
    and importlib.util.find_spec("axe_playwright_python") is not None
)


class VerifyUiHelperTests(SimpleTestCase):
    def test_screen_name_for_paths_and_urls(self):
        self.assertEqual(screen_name_for("/documents/shipment/statement/"), "statement")
        self.assertEqual(
            screen_name_for("/documents/shipment/create-statement/"),
            "create-statement",
        )
        self.assertEqual(screen_name_for("file:///tmp/broken_page.html"), "broken_page")

    def test_arbitrary_class_check_flags_hex_and_fixed_px_width(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tpl = Path(tmpdir) / "bad.html"
            tpl.write_text(
                '<div class="bg-[#ff0000] w-[123px] text-slate-900">ok</div>\n',
                encoding="utf-8",
            )
            issues = check_templates_for_arbitrary_classes([str(tpl)])

        self.assertEqual(len(issues), 2)
        self.assertIn("bg-[#ff0000]", issues[0])
        self.assertIn("w-[123px]", issues[1])


@skipUnless(HAS_PLAYWRIGHT, "playwright and axe-playwright-python are not installed")
class VerifyUiBrowserTests(SimpleTestCase):
    def _run_html(self, html: str) -> list[str]:
        from scripts.verify_ui import run_browser_checks

        with tempfile.TemporaryDirectory() as tmpdir:
            page_path = Path(tmpdir) / "fixture.html"
            page_path.write_text(html, encoding="utf-8")
            return run_browser_checks(page_path.as_uri(), width=1093)

    def test_detects_horizontal_scroll_missing_label_and_cell_overflow(self):
        html = """<!doctype html>
<html lang="vi">
  <head><meta charset="utf-8"><title>Broken UI fixture</title></head>
  <body>
    <main>
      <h1>Broken fixture</h1>
      <div style="width: 1400px;">Wide block</div>
      <input id="orphan-input" type="text">
      <button id="icon-only" type="button"></button>
      <table style="table-layout: fixed; width: 120px;">
        <thead><tr><th scope="col">Col</th></tr></thead>
        <tbody>
          <tr>
            <td id="overflow-cell" style="width: 40px; white-space: nowrap;">
              SuperLongTextWithoutSpaces1234567890
            </td>
          </tr>
        </tbody>
      </table>
    </main>
  </body>
</html>
"""
        issues = self._run_html(html)
        joined = "\n".join(issues)

        self.assertIn("page scrolls horizontally", joined)
        self.assertIn("#orphan-input", joined)
        self.assertIn("missing an accessible label", joined)
        self.assertIn("#icon-only", joined)
        self.assertIn("#overflow-cell", joined)
        self.assertIn("text overflows cell", joined)

    def test_clean_fixture_passes_without_issues(self):
        html = """<!doctype html>
<html lang="vi">
  <head><meta charset="utf-8"><title>Clean UI fixture</title></head>
  <body>
    <main style="color: #111827; background: #ffffff; padding: 16px;">
      <h1>Clean fixture</h1>
      <label for="date-field">Ngày bảng kê</label>
      <input id="date-field" type="date">
      <button type="submit">Tải xuống</button>
    </main>
  </body>
</html>
"""
        issues = self._run_html(html)

        self.assertEqual(issues, [])
