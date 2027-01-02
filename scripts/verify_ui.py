"""Verify a single screen's layout, accessibility, and console errors at 1093 px width.

Usage:
  .venv\\Scripts\\python.exe scripts\\verify_ui.py /documents/shipment/statement/
  .venv\\Scripts\\python.exe scripts\\verify_ui.py file:///path/to/broken.html --no-screenshot
"""

from __future__ import annotations

import argparse
import os
import re
import secrets
import shutil
import sys
import tempfile
import threading
from pathlib import Path
from urllib.parse import urlparse

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MAX_ISSUES = 20
DEFAULT_WIDTH = 1093
DEFAULT_HEIGHT = 768
ARBITRARY_CLASS_RE = re.compile(
    r"\b(?:bg|text|border|ring|fill|stroke)-\[#[0-9a-fA-F]{3,8}\]|\bw-\[\d+px\]"
)

LAYOUT_CHECK_JS = """
() => {
  const issues = [];
  const push = (selector, message) => {
    if (issues.length < 50) issues.push({ selector, message });
  };

  const describe = (el) => {
    if (el.id) return `#${el.id}`;
    const tag = el.tagName.toLowerCase();
    const cls = typeof el.className === "string"
      ? el.className.trim().split(/\\s+/).filter(Boolean).slice(0, 2).join(".")
      : "";
    return cls ? `${tag}.${cls}` : tag;
  };

  const isVisible = (el) => {
    const style = window.getComputedStyle(el);
    if (style.display === "none" || style.visibility === "hidden" || style.opacity === "0") {
      return false;
    }
    const rect = el.getBoundingClientRect();
    return rect.width > 0 && rect.height > 0;
  };

  // 1. Horizontal scroll on the page
  if (document.documentElement.scrollWidth > window.innerWidth + 1) {
    const sw = document.documentElement.scrollWidth;
    const iw = window.innerWidth;
    push("html", `page scrolls horizontally (${sw}px > ${iw}px)`);
  }

  // 2. Inputs without accessible label
  const inputs = document.querySelectorAll("input, select, textarea");
  for (const el of inputs) {
    const type = (el.getAttribute("type") || "").toLowerCase();
    if (["hidden", "submit", "button", "reset", "image"].includes(type)) continue;
    if (!isVisible(el)) continue;
    const labelSelector = el.id ? `label[for="${CSS.escape(el.id)}"]` : "";
    const hasForLabel = Boolean(labelSelector && document.querySelector(labelSelector));
    const hasWrappingLabel = Boolean(el.closest("label"));
    const hasAriaLabel = Boolean((el.getAttribute("aria-label") || "").trim());
    const hasAriaLabelledBy = Boolean((el.getAttribute("aria-labelledby") || "").trim());
    const hasTitle = Boolean((el.getAttribute("title") || "").trim());
    if (!hasForLabel && !hasWrappingLabel && !hasAriaLabel && !hasAriaLabelledBy && !hasTitle) {
      push(describe(el), "input is missing an accessible label");
    }
  }

  // 3. Buttons without accessible name
  const buttons = document.querySelectorAll('button, [role="button"]');
  for (const el of buttons) {
    if (!isVisible(el)) continue;
    const text = (el.innerText || el.textContent || "").trim();
    const hasAriaLabel = Boolean((el.getAttribute("aria-label") || "").trim());
    const hasAriaLabelledBy = Boolean((el.getAttribute("aria-labelledby") || "").trim());
    const hasTitle = Boolean((el.getAttribute("title") || "").trim());
    if (!text && !hasAriaLabel && !hasAriaLabelledBy && !hasTitle) {
      push(describe(el), "button is missing an accessible name");
    }
  }

  // 4. Text overflow inside cells/controls and wrapping numeric/code/date cells
  const codeOrDateRe = new RegExp(
    "^(?:\\d{1,3}(?:[.,]\\d{3})*|\\d+(?:[.,]\\d+)?|"
      + "\\d{1,2}/\\d{1,2}/\\d{2,4}|\\d{4}-\\d{2}-\\d{2})$"
  );
  const overflowCandidates = document.querySelectorAll("td, th");
  for (const el of overflowCandidates) {
    if (!isVisible(el)) continue;
    const style = window.getComputedStyle(el);
    const hasEllipsis = style.textOverflow === "ellipsis" && style.overflowX === "hidden";
    const allowsScroll = style.overflowX === "auto" || style.overflowX === "scroll";
    if (!hasEllipsis && !allowsScroll && el.scrollWidth > el.clientWidth + 1) {
      push(describe(el), `text overflows cell (${el.scrollWidth}px > ${el.clientWidth}px)`);
    }
    const text = (el.innerText || "").trim();
    if (text && codeOrDateRe.test(text)) {
      const range = document.createRange();
      range.selectNodeContents(el);
      const rects = Array.from(range.getClientRects()).filter((r) => r.width > 0 && r.height > 0);
      const distinctLines = new Set(rects.map((r) => Math.round(r.top))).size;
      if (distinctLines > 1) {
        push(describe(el), `numeric/date cell wraps onto ${distinctLines} lines ("${text}")`);
      }
    }
  }

  return issues;
}
"""

FORM_GEOMETRY_CHECK_JS = """
() => {
  const issues = [];
  const push = (selector, message) => {
    if (issues.length < 50) issues.push({ selector, message });
  };
  const visible = (el) => {
    const style = getComputedStyle(el);
    const rect = el.getBoundingClientRect();
    return style.display !== "none" && style.visibility !== "hidden"
      && rect.width > 0 && rect.height > 0;
  };
  const labelTextRect = (el) => {
    const label = el.labels && el.labels[0];
    if (!label) return null;
    const target = label.querySelector(".field-label") || label.querySelector("span") || label;
    const range = document.createRange();
    range.selectNodeContents(target);
    return Array.from(range.getClientRects()).find((rect) => rect.width > 0 && rect.height > 0)
      || target.getBoundingClientRect();
  };
  const rowContainer = (el) => {
    let ancestor = el.parentElement;
    let row = null;
    while (ancestor && ancestor.tagName !== "FORM") {
      const style = getComputedStyle(ancestor);
      if (style.display === "flex" && style.flexDirection === "row"
          && style.flexWrap === "nowrap") row = ancestor;
      ancestor = ancestor.parentElement;
    }
    const form = el.closest("form");
    if (form) {
      const style = getComputedStyle(form);
      if (style.display === "flex" && style.flexDirection === "row"
          && style.flexWrap === "nowrap") row = form;
    }
    return row;
  };
  const controls = Array.from(document.querySelectorAll(
    "form .field:not([type='hidden']):not([type='checkbox']):not([type='radio']), "
      + "form .select, form .btn"
  )).filter(visible);

  for (let i = 0; i < controls.length; i += 1) {
    const left = controls[i];
    const leftRect = left.getBoundingClientRect();
    const leftForm = left.closest("form");
    for (let j = i + 1; j < controls.length; j += 1) {
      const right = controls[j];
      if (right.closest("form") !== leftForm) continue;
      const rightRect = right.getBoundingClientRect();
      const overlap = Math.min(leftRect.bottom, rightRect.bottom)
        - Math.max(leftRect.top, rightRect.top);
      const sameRow = rowContainer(left) && rowContainer(left) === rowContainer(right);
      if (!sameRow && overlap < Math.min(leftRect.height, rightRect.height) * 0.5) continue;

      const leftName = left.id || left.tagName.toLowerCase();
      const rightName = right.id || right.tagName.toLowerCase();
      const pair = `${leftName} / ${rightName}`;
      if (Math.abs(leftRect.height - rightRect.height) > 1) {
        push(pair, `field heights differ (${leftRect.height}px vs ${rightRect.height}px)`);
      }
      if (Math.abs(leftRect.top - rightRect.top) > 1) {
        push(pair, `controls are not top-aligned (${leftRect.top}px vs ${rightRect.top}px)`);
      }

      const leftLabel = labelTextRect(left);
      const rightLabel = labelTextRect(right);
      if (leftLabel && rightLabel && Math.abs(leftLabel.top - rightLabel.top) > 1) {
        push(pair, `labels are not top-aligned (${leftLabel.top}px vs ${rightLabel.top}px)`);
      }
    }
  }
  return issues;
}
"""


def screen_name_for(target: str) -> str:
    parsed = urlparse(target)
    path = parsed.path if parsed.scheme else target
    parts = [p for p in path.split("/") if p]
    raw = parts[-1] if parts else "home"
    raw = re.sub(r"\.html?$", "", raw, flags=re.IGNORECASE)
    sanitized = re.sub(r"[^a-zA-Z0-9_-]+", "-", raw).strip("-").lower()
    return sanitized or "screen"


def check_templates_for_arbitrary_classes(template_paths: list[str]) -> list[str]:
    issues: list[str] = []
    for raw_path in template_paths:
        path = Path(raw_path)
        if not path.exists():
            issues.append(f"{raw_path} — template file not found")
            continue
        content = path.read_text(encoding="utf-8")
        for line_no, line in enumerate(content.splitlines(), start=1):
            for match in ARBITRARY_CLASS_RE.finditer(line):
                issues.append(f"{raw_path}:{line_no} — arbitrary class {match.group(0)}")
    return issues


class EphemeralDjangoServer:
    """Run Django against a temporary SQLite DB (never touches db.sqlite3 or .env)."""

    def __init__(self) -> None:
        self._tmpdir = Path(tempfile.mkdtemp(prefix="docs-hub-verify-ui-"))
        self._server = None
        self._thread = None
        self.base_url = ""
        self.username = "verify-ui-temp-user"
        self.password = secrets.token_urlsafe(18)

    def __enter__(self) -> EphemeralDjangoServer:
        sys.path.insert(0, str(PROJECT_ROOT))
        os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
        os.environ["DJANGO_DEBUG"] = "1"
        os.environ["DJANGO_SKIP_DOTENV"] = "1"
        os.environ["DJANGO_SECRET_KEY"] = secrets.token_urlsafe(32)

        import django
        from django.conf import settings
        from django.contrib.auth import get_user_model
        from django.contrib.staticfiles.handlers import StaticFilesHandler
        from django.core.handlers.wsgi import WSGIHandler
        from django.core.management import call_command
        from django.core.servers.basehttp import ThreadedWSGIServer, WSGIRequestHandler

        class QuietRequestHandler(WSGIRequestHandler):
            def log_message(self, format, *args):  # noqa: A002
                return

        settings.DATABASES["default"]["NAME"] = str(self._tmpdir / "verify.sqlite3")
        django.setup()
        call_command("migrate", verbosity=0)
        user_model = get_user_model()
        user_model.objects.create_user(username=self.username, password=self.password)

        self._server = ThreadedWSGIServer(("127.0.0.1", 0), QuietRequestHandler)
        self._server.set_app(StaticFilesHandler(WSGIHandler()))
        port = self._server.server_address[1]
        self.base_url = f"http://127.0.0.1:{port}"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
        if self._thread is not None:
            self._thread.join(timeout=5)
        from contextlib import suppress

        with suppress(Exception):
            from django.db import connections

            connections.close_all()
        shutil.rmtree(self._tmpdir, ignore_errors=True)


def run_browser_checks(
    target_url: str,
    *,
    width: int,
    login_url: str | None = None,
    username: str | None = None,
    password: str | None = None,
    screenshot_path: Path | None = None,
) -> list[str]:
    from axe_playwright_python.sync_playwright import Axe
    from playwright.sync_api import sync_playwright

    issues: list[str] = []
    console_errors: list[str] = []
    failed_requests: list[str] = []
    is_file = target_url.startswith("file://")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": width, "height": DEFAULT_HEIGHT})
        page = context.new_page()

        def on_console(msg) -> None:
            if msg.type == "error":
                console_errors.append(f"console — {msg.text}")

        def on_pageerror(err) -> None:
            console_errors.append(f"pageerror — {err}")

        def on_response(response) -> None:
            if not is_file and response.status >= 400:
                failed_requests.append(f"{response.url} — HTTP {response.status}")

        def on_requestfailed(request) -> None:
            if not is_file:
                failure = request.failure or "request failed"
                failed_requests.append(f"{request.url} — {failure}")

        page.on("console", on_console)
        page.on("pageerror", on_pageerror)
        page.on("response", on_response)
        page.on("requestfailed", on_requestfailed)

        if login_url and username and password:
            page.goto(login_url, wait_until="networkidle")
            page.fill('input[name="username"]', username)
            page.fill('input[name="password"]', password)
            page.click('button[type="submit"], input[type="submit"]')
            page.wait_for_load_state("networkidle")
            # Clear login-time noise before checking the target screen.
            console_errors.clear()
            failed_requests.clear()

        page.goto(target_url, wait_until="networkidle")
        page.wait_for_timeout(150)

        layout_issues = page.evaluate(LAYOUT_CHECK_JS)
        for item in layout_issues:
            issues.append(f"{item['selector']} — {item['message']}")

        axe_results = Axe().run(page)
        for violation in axe_results.response.get("violations", []):
            rule_id = violation.get("id", "axe")
            help_text = violation.get("help", "")
            nodes = violation.get("nodes", [])
            if not nodes:
                issues.append(f"page — axe {rule_id}: {help_text}")
            for node in nodes:
                targets = node.get("target", ["page"])
                selector = ", ".join(str(t) for t in targets)
                issues.append(f"{selector} — axe {rule_id}: {help_text}")

        issues.extend(console_errors)
        issues.extend(failed_requests)

        if screenshot_path is not None:
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(screenshot_path), full_page=True)

        context.close()
        browser.close()

    return issues


def _bounds_from_quad(quad: list[float]) -> dict[str, float]:
    xs = quad[0::2]
    ys = quad[1::2]
    left, right = min(xs), max(xs)
    top, bottom = min(ys), max(ys)
    return {
        "left": left,
        "right": right,
        "top": top,
        "bottom": bottom,
        "width": right - left,
        "height": bottom - top,
    }


def check_select_picker_geometry(page) -> list[str]:
    if not page.evaluate("() => CSS.supports('appearance: base-select')"):
        return []

    from playwright.sync_api import Error as PlaywrightError

    issues: list[str] = []
    cdp = page.context.new_cdp_session(page)
    try:
        root_id = cdp.send("DOM.getDocument", {"depth": 1})["root"]["nodeId"]
        node_ids = cdp.send(
            "DOM.querySelectorAll",
            {"nodeId": root_id, "selector": "select.select"},
        )["nodeIds"]

        for index, node_id in enumerate(node_ids):
            locator = page.locator("select.select").nth(index)
            if not locator.is_visible():
                continue

            element_id = locator.get_attribute("id")
            selector = f"#{element_id}" if element_id else f"select.select:nth-match({index + 1})"
            control = locator.bounding_box()
            if control is None:
                issues.append(f"{selector} — select has no measurable box")
                continue

            node = cdp.send(
                "DOM.describeNode",
                {"nodeId": node_id, "depth": 3, "pierce": True},
            )["node"]
            picker = next(
                (
                    pseudo
                    for pseudo in node.get("pseudoElements", [])
                    if pseudo.get("pseudoType") == "picker-icon"
                ),
                None,
            )
            if picker is None:
                issues.append(f"{selector} — picker icon is missing")
                continue

            try:
                picker_box = _bounds_from_quad(
                    cdp.send("DOM.getBoxModel", {"nodeId": picker["nodeId"]})["model"]["content"]
                )
            except PlaywrightError as exc:
                issues.append(f"{selector} — picker icon cannot be measured ({exc})")
                continue

            control_top = control["y"]
            control_bottom = control_top + control["height"]
            control_left = control["x"]
            control_right = control_left + control["width"]
            center_delta = abs(
                (picker_box["top"] + picker_box["bottom"]) / 2 - (control_top + control_bottom) / 2
            )
            right_gap = control_right - picker_box["right"]
            if (
                picker_box["left"] < control_left
                or picker_box["right"] > control_right
                or center_delta > 1
                or not 4 <= right_gap <= 16
                or picker_box["width"] > control["width"] / 4
            ):
                issues.append(
                    f"{selector} — picker icon geometry is not inline/right-aligned "
                    f"(center delta {center_delta:.1f}px, right gap {right_gap:.1f}px, "
                    f"icon width {picker_box['width']:.1f}px)"
                )

            value_backend_id = None
            pending = list(node.get("children", []))
            while pending:
                child = pending.pop()
                if child.get("nodeName") == "SELECTEDCONTENT":
                    value_backend_id = child.get("backendNodeId")
                    break
                pending.extend(child.get("children", []))

            if value_backend_id is None:
                for shadow_root in node.get("shadowRoots", []):
                    for child in shadow_root.get("children", []):
                        if child.get(
                            "nodeName"
                        ) == "DIV" and "-internal-select-inner-element" in child.get(
                            "attributes", []
                        ):
                            value_backend_id = child.get("backendNodeId")
                            break
                    if value_backend_id is not None:
                        break

            if value_backend_id is None:
                issues.append(f"{selector} — selected value box is missing")
                continue

            try:
                value_node_id = cdp.send(
                    "DOM.pushNodesByBackendIdsToFrontend",
                    {"backendNodeIds": [value_backend_id]},
                )["nodeIds"][0]
                value_box = _bounds_from_quad(
                    cdp.send("DOM.getBoxModel", {"nodeId": value_node_id})["model"]["content"]
                )
            except PlaywrightError as exc:
                issues.append(f"{selector} — selected value box cannot be measured ({exc})")
                continue

            value_center = (value_box["top"] + value_box["bottom"]) / 2
            if abs(value_center - (control_top + control_bottom) / 2) > 1:
                issues.append(f"{selector} — selected value is not vertically centered with picker")
            if value_box["right"] > picker_box["left"] + 1:
                issues.append(f"{selector} — selected value overlaps picker icon")
    finally:
        cdp.detach()

    return issues


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check a Docs Hub screen at 1093 px width and capture a screenshot."
    )
    parser.add_argument(
        "target",
        help="URL path (e.g. /documents/shipment/statement/) or full http/file URL.",
    )
    parser.add_argument("--width", type=int, default=DEFAULT_WIDTH, help="Viewport width in px.")
    parser.add_argument("--state", default="", help="Optional state label for screenshot naming.")
    parser.add_argument(
        "--base-url",
        default="",
        help="Use an already-running server URL instead of spawning a temporary Django server.",
    )
    parser.add_argument(
        "--template",
        action="append",
        default=[],
        help="Optional template file(s) to scan for arbitrary [#...] or w-[...px] classes.",
    )
    parser.add_argument(
        "--no-screenshot",
        action="store_true",
        help="Skip saving docs/screenshots/<screen>/<width>.png.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    issues = check_templates_for_arbitrary_classes(args.template)

    screenshot_path: Path | None = None
    if not args.no_screenshot:
        name = screen_name_for(args.target)
        suffix = f"-{args.state}" if args.state else ""
        screenshot_path = PROJECT_ROOT / "docs" / "screenshots" / name / f"{args.width}{suffix}.png"

    parsed = urlparse(args.target)
    if parsed.scheme in {"http", "https", "file"}:
        issues.extend(
            run_browser_checks(args.target, width=args.width, screenshot_path=screenshot_path)
        )
    elif args.base_url:
        target_url = args.base_url.rstrip("/") + "/" + args.target.lstrip("/")
        issues.extend(
            run_browser_checks(target_url, width=args.width, screenshot_path=screenshot_path)
        )
    else:
        with EphemeralDjangoServer() as server:
            target_url = server.base_url.rstrip("/") + "/" + args.target.lstrip("/")
            login_url = server.base_url + "/accounts/login/"
            issues.extend(
                run_browser_checks(
                    target_url,
                    width=args.width,
                    login_url=login_url,
                    username=server.username,
                    password=server.password,
                    screenshot_path=screenshot_path,
                )
            )

    if issues:
        for line in issues[:MAX_ISSUES]:
            print(line)
        return 1

    print("UI OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
