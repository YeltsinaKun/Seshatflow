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

    def _run_geometry_html(self, html: str) -> list[str]:
        from playwright.sync_api import sync_playwright

        from scripts.verify_ui import (
            FORM_GEOMETRY_CHECK_JS,
            check_select_picker_geometry,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            page_path = Path(tmpdir) / "fixture.html"
            page_path.write_text(html, encoding="utf-8")

            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                page = browser.new_page(viewport={"width": 1093, "height": 900})
                page.goto(page_path.as_uri())
                geometry_issues = page.evaluate(FORM_GEOMETRY_CHECK_JS)
                issues = [f"{item['selector']} — {item['message']}" for item in geometry_issues]
                issues.extend(check_select_picker_geometry(page))
                browser.close()

        return issues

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

    def test_detects_form_geometry_and_wrapped_select_picker(self):
        html = """<!doctype html>
<html lang="vi">
  <head>
    <meta charset="utf-8">
    <title>Misaligned form fixture</title>
    <style>
      .row { display: flex; align-items: flex-end; gap: 8px; }
      .field {
        box-sizing: border-box;
        min-height: 40px;
        padding: 8px 12px;
        font: 14px/1.5 sans-serif;
      }
      input.field { height: 40px; }
      .btn {
        box-sizing: border-box;
        height: 40px;
        padding: 8px 12px;
        font: 14px/1.5 sans-serif;
      }
      select.select { appearance: base-select; display: block; }
      select.select::picker-icon { display: block; }
    </style>
  </head>
  <body>
    <main>
      <h1>Filter shipments</h1>
      <form>
        <div class="row">
          <label for="delivery-date">
            <span>Delivery date</span>
            <input id="delivery-date" class="field" type="date">
          </label>
          <label for="sort-order">
            <span>Sort by</span>
            <select id="sort-order" class="field select">
              <option selected>Ascending</option>
              <option>Descending</option>
            </select>
          </label>
          <button id="export-button" class="btn" type="button">Export</button>
        </div>
      </form>
    </main>
  </body>
</html>
"""
        issues = self._run_geometry_html(html)
        joined = "\n".join(issues)

        self.assertIn("field heights differ", joined)
        self.assertIn("controls are not top-aligned", joined)
        self.assertIn("labels are not top-aligned", joined)
        self.assertIn("sort-order / export-button", joined)
        self.assertIn("#sort-order — picker icon geometry", joined)

    def test_long_select_value_and_picker_remain_inside_control(self):
        html = """<!doctype html>
<html lang="vi">
  <head>
    <meta charset="utf-8">
    <title>Long select value fixture</title>
    <style>
      .row { display: flex; align-items: flex-end; gap: 12px; }
      .field-label { display: block; margin-bottom: 4px; }
      .field {
        box-sizing: border-box;
        min-height: 40px;
        padding: 8px 12px;
        font: 14px/1.5 sans-serif;
      }
      input.field { height: 40px; }
      .btn {
        box-sizing: border-box;
        height: 40px;
        padding: 8px 12px;
        font: 14px/1.5 sans-serif;
      }
      select.select, select.select::picker(select) { appearance: base-select; }
      #batch-control { width: 256px; min-width: 0; }
      #batch-control > label { display: block; width: 100%; min-width: 0; }
      .statement-batch-select {
        display: flex;
        align-items: center;
        min-width: 0;
        white-space: nowrap;
      }
      .statement-batch-select > button {
        box-sizing: border-box;
        display: flex;
        align-items: center;
        width: 100%;
        min-width: 0;
        padding: 0;
        border: 0;
        background: transparent;
        color: inherit;
        font: inherit;
      }
      .statement-batch-select > button > selectedcontent {
        display: block;
        flex: 1 1 auto;
        min-width: 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .statement-batch-select::picker-icon {
        flex: 0 0 auto;
        margin-inline-start: auto;
      }
    </style>
  </head>
  <body>
    <main>
      <h1>Filter shipments</h1>
      <form>
        <div class="row">
          <label for="delivery-date">
            <span class="field-label">Delivery date</span>
            <input id="delivery-date" class="field" type="date">
          </label>
          <div id="batch-control">
            <label for="batch">
              <span class="field-label">View recent file import</span>
              <select id="batch" class="field select statement-batch-select">
                <button type="button" data-select-button>
                  <selectedcontent></selectedcontent>
                </button>
                <option selected>__LONG_FILENAME__</option>
                <option>Latest import</option>
              </select>
            </label>
          </div>
          <button id="export-button" class="btn" type="button">Export</button>
        </div>
      </form>
    </main>
  </body>
</html>
"""
        html = html.replace("__LONG_FILENAME__", "Warehouse-" + "A" * 60 + ".xlsx")
        issues = self._run_geometry_html(html)

        self.assertEqual(issues, [])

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
