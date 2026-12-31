import importlib
from contextlib import contextmanager

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import clear_url_caches

import config.urls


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
        self.assertContains(response, 'aria-invalid="true"')
        self.assertContains(response, 'aria-describedby="preview-error-message"')
        self.assertContains(response, 'class="checkbox"')
