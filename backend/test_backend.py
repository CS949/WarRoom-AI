import unittest

from pathlib import Path

from app import app, FRONTEND_DIST


class TestAppServing(unittest.TestCase):

    def setUp(self):

        self.client = app.test_client()


    def test_01_health_endpoint(self):

        response = self.client.get("/health")

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.get_json()["status"],
            "healthy"
        )


    def test_02_frontend_build_exists(self):

        self.assertTrue(

            (FRONTEND_DIST / "index.html").is_file(),

            "Run npm run build in the frontend folder"

        )


    def test_03_homepage_served(self):

        response = self.client.get("/")

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertIn(
            "text/html",
            response.content_type
        )


    def test_04_history_page_served(self):

        response = self.client.get("/history")

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertIn(
            "text/html",
            response.content_type
        )


    def test_05_about_page_served(self):

        response = self.client.get("/about")

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertIn(
            "text/html",
            response.content_type
        )


    def test_06_compiled_assets_served(self):

        assets_directory = FRONTEND_DIST / "assets"

        javascript_files = list(
            assets_directory.glob("*.js")
        )

        self.assertTrue(
            javascript_files,
            "No compiled JavaScript files found"
        )

        for file in javascript_files:

            response = self.client.get(
                f"/assets/{file.name}"
            )

            self.assertEqual(
                response.status_code,
                200
            )


    def test_07_history_api_available(self):

        response = self.client.get("/api/history")

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.get_json(),
            []
        )


    def test_08_unknown_api_returns_404(self):

        response = self.client.get(
            "/api/not-found"
        )

        self.assertEqual(
            response.status_code,
            404
        )

        self.assertFalse(
            response.get_json()["success"]
        )


    def test_09_invalid_api_method(self):

        response = self.client.get(
            "/api/analyze"
        )

        self.assertEqual(
            response.status_code,
            405
        )


    def test_10_missing_asset_returns_404(self):

        response = self.client.get(
            "/assets/missing-file.js"
        )

        self.assertEqual(
            response.status_code,
            404
        )


    def test_11_security_headers(self):

        response = self.client.get("/health")

        self.assertEqual(

            response.headers.get(
                "X-Content-Type-Options"
            ),

            "nosniff"

        )

        self.assertEqual(

            response.headers.get(
                "X-Frame-Options"
            ),

            "DENY"

        )


    def test_12_private_api_cache_protection(self):

        response = self.client.get(
            "/api/history"
        )

        self.assertEqual(

            response.headers.get(
                "Cache-Control"
            ),

            "no-store"

        )


    def test_13_debug_disabled(self):

        self.assertFalse(app.debug)


    def test_14_environment_file_not_served(self):

        response = self.client.get("/.env")

        self.assertEqual(
            response.status_code,
            404
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
