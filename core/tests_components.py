import importlib
from contextlib import contextmanager
from html.parser import HTMLParser
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import clear_url_caches

import config.urls

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DISPLAY_UTILITIES = {
    "block",
    "inline",
    "inline-block",
    "flex",
    "inline-flex",
    "grid",
    "inline-grid",
    "contents",
    "flow-root",
    "table",
    "inline-table",
    "table-caption",
    "table-cell",
    "table-column",
    "table-column-group",
    "table-footer-group",
    "table-header-group",
    "table-row",
    "table-row-group",
    "list-item",
}
BUTTON_COMPONENT_EXCEPTION_ATTRIBUTES = {
    "data-select-button",
    "data-sidebar-logo-toggle",
    "data-sidebar-toggle",
    "data-sidebar-parent-toggle",
    "data-sidebar-tooltip",
    "data-theme-toggle",
    "data-language-menu-toggle",
    "data-clear-input",
}


class ComponentMarkupAudit(HTMLParser):
    def __init__(self, template_path):
        super().__init__()
        self.template_path = template_path
        self.violations = []
        self.language_flag_count = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())

        if tag == "button":
            is_exception = (
                bool(BUTTON_COMPONENT_EXCEPTION_ATTRIBUTES.intersection(attributes))
                or attributes.get("role") == "menuitemradio"
            )
            if not is_exception and "btn" not in classes:
                self.violations.append(f"{self.template_path}: button without .btn")

        if tag == "select" and "select" not in classes:
            self.violations.append(f"{self.template_path}: select without .select")

        if tag == "input" and attributes.get("type") == "checkbox" and "checkbox" not in classes:
            self.violations.append(f"{self.template_path}: checkbox without .checkbox")

        component_classes = classes.intersection({"btn", "select", "checkbox"})
        display_classes = {
            class_name
            for class_name in classes
            if class_name.rsplit(":", 1)[-1].strip("!") in DISPLAY_UTILITIES
        }
        if component_classes and display_classes:
            self.violations.append(
                f"{self.template_path}: display utility on component "
                f"{', '.join(sorted(display_classes))}"
            )

        if tag == "label" and "file-picker__button" in classes:
            if not {"btn", "btn-primary"}.issubset(classes):
                self.violations.append(
                    f"{self.template_path}: file picker without primary button classes"
                )

        if tag == "svg":
            is_icon_partial = self.template_path.startswith("templates/components/icons/")
            is_language_flag = (
                self.template_path == "templates/partials/interface_preferences.html"
                and attributes.get("viewbox") == "0 0 24 16"
            )
            if is_language_flag:
                self.language_flag_count += 1
            elif not is_icon_partial:
                self.violations.append(
                    f"{self.template_path}: inline SVG outside icon partial or language flag"
                )


class SharedComponentMarkupTests(TestCase):
    def test_display_utility_audit_allows_hidden_but_rejects_layout_classes(self):
        parser = ComponentMarkupAudit("fixture.html")
        parser.feed(
            '<button class="btn flex">Save</button>'
            '<button class="btn md:flex">Responsive</button>'
            '<select class="field select block"></select>'
            '<input class="checkbox grid" type="checkbox">'
            '<button class="btn hidden">Hidden</button>'
        )

        self.assertEqual(
            parser.violations,
            [
                "fixture.html: display utility on component flex",
                "fixture.html: display utility on component md:flex",
                "fixture.html: display utility on component block",
                "fixture.html: display utility on component grid",
            ],
        )

    def test_templates_use_shared_controls_and_lucide_icons(self):
        template_roots = (PROJECT_ROOT / "templates", PROJECT_ROOT / "documents" / "templates")
        violations = []
        language_flag_count = 0

        for template_root in template_roots:
            for path in sorted(template_root.rglob("*.html")):
                relative_path = path.relative_to(PROJECT_ROOT).as_posix()
                parser = ComponentMarkupAudit(relative_path)
                parser.feed(path.read_text(encoding="utf-8"))
                parser.close()
                violations.extend(parser.violations)
                language_flag_count += parser.language_flag_count

        self.assertEqual(violations, [], "\n".join(violations))
        self.assertEqual(
            language_flag_count,
            4,
            "Only the four existing language flag SVGs are exempt.",
        )

    def test_lucide_partials_share_accessible_defaults(self):
        icon_root = PROJECT_ROOT / "templates" / "components" / "icons"
        icon_templates = sorted(icon_root.glob("*.html"))
        self.assertTrue(icon_templates)

        for path in icon_templates:
            with self.subTest(icon=path.stem):
                source = path.read_text(encoding="utf-8")
                self.assertEqual(source.count("<svg"), 1)
                self.assertTrue(source.lstrip().startswith("<svg"))
                self.assertTrue(source.rstrip().endswith("</svg>"))
                self.assertIn("{{ class|default:'size-4' }}", source)
                self.assertIn('stroke="currentColor"', source)
                self.assertIn('stroke-width="2"', source)
                self.assertIn('aria-hidden="true"', source)


class ComponentShowcaseTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="components-preview",
        )

    @contextmanager
    def debug_urlconf(self, debug):
        try:
            with override_settings(DEBUG=debug):
                importlib.reload(config.urls)
                clear_url_caches()
                yield
        finally:
            importlib.reload(config.urls)
            clear_url_caches()

    def test_route_is_unavailable_when_debug_is_disabled(self):
        with self.debug_urlconf(False):
            response = self.client.get("/dev/components/")

        self.assertEqual(response.status_code, 404)

    def test_route_requires_login_and_renders_component_states(self):
        with self.debug_urlconf(True):
            response = self.client.get("/dev/components/")
            self.assertRedirects(response, "/accounts/login/?next=/dev/components/")

            self.client.force_login(self.user)
            response = self.client.get("/dev/components/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="btn btn-primary"')
        self.assertContains(response, 'class="field w-full"')
        self.assertContains(response, 'class="field select w-full"')
        self.assertContains(response, "<select")
        self.assertContains(response, 'aria-invalid="true"')
        self.assertContains(response, 'aria-describedby="preview-error-message"')
        self.assertContains(response, "lucide-circle-check size-4 shrink-0")
        self.assertContains(response, "lucide-triangle-alert size-4 shrink-0")
        self.assertContains(response, "lucide-circle-x size-4 shrink-0")
        self.assertContains(
            response,
            "lucide-loader-circle size-4 shrink-0 animate-spin motion-reduce:animate-none",
        )
        self.assertContains(response, 'stroke="currentColor"')
        self.assertContains(response, 'aria-hidden="true"')
        self.assertContains(response, 'class="checkbox"')

    def test_login_page_uses_component_button_and_lucide_password_icons(self):
        response = self.client.get("/accounts/login/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="btn btn-primary w-full"')
        self.assertContains(response, "lucide-eye size-4")
        self.assertContains(response, "lucide-eye-off hidden size-4")
        self.assertContains(response, "data-eye-show")
        self.assertContains(response, "data-eye-hide")
