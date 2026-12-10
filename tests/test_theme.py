"""Tests for the light / dark theme button (uses Flask's test client)."""

import unittest

from app import create_app


class ThemeTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def theme_on_page(self):
        page = self.client.get("/gifts").get_data(as_text=True)
        return page.split('data-theme="')[1].split('"')[0]

    def test_default_is_auto(self):
        self.assertEqual(self.theme_on_page(), "auto")

    def test_button_cycles_auto_dark_light(self):
        themes = []
        for _ in range(3):
            self.client.post("/theme", data={"next": "/gifts"})
            themes.append(self.theme_on_page())
        self.assertEqual(themes, ["dark", "light", "auto"])

    def test_goes_back_to_the_same_page(self):
        response = self.client.post("/theme", data={"next": "/report"})
        self.assertEqual(response.headers["Location"], "/report")

    def test_never_redirects_to_another_site(self):
        for bad in ["https://example.com", "//example.com", ""]:
            response = self.client.post("/theme", data={"next": bad})
            self.assertEqual(response.headers["Location"], "/")


if __name__ == "__main__":
    unittest.main()
