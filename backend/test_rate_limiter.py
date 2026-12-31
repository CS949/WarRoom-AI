import unittest

from unittest.mock import patch

from app import app


class TestRateLimiter(unittest.TestCase):

    def setUp(self):

        # Mock Cloudflare Turnstile verification
        # Only applies during automated testing
        turnstile_patch = patch(
            "routes.analyze.verify_turnstile",
            return_value=True
        )

        self.mock_turnstile = turnstile_patch.start()

        self.addCleanup(turnstile_patch.stop)


    def test_01_daily_limit_reached(self):

        with (
            patch(
                "routes.analyze.reserve_analysis",
                return_value=False
            ) as mock_limit,

            patch(
                "routes.analyze.run_all_agents"
            ) as mock_agents,

            patch(
                "routes.analyze.generate_moderator_report"
            ) as mock_moderator,

            patch(
                "routes.analyze.decisions_collection"
            ) as mock_database
        ):

            with app.test_client() as client:

                response = client.post(
                    "/api/analyze",
                    json={
                        "decision": "Test daily limit",
                        "turnstile_token": "mock-valid-token"
                    }
                )

            self.assertEqual(
                response.status_code,
                429
            )

            self.mock_turnstile.assert_called_once_with(
                "mock-valid-token"
            )

            mock_limit.assert_called_once()
            mock_agents.assert_not_called()
            mock_moderator.assert_not_called()
            mock_database.insert_one.assert_not_called()


    def test_02_invalid_input_no_quota_used(self):

        with patch(
            "routes.analyze.reserve_analysis"
        ) as mock_limit:

            with app.test_client() as client:

                response = client.post(
                    "/api/analyze",
                    json={
                        "decision": "   "
                    }
                )

            self.assertEqual(
                response.status_code,
                400
            )

            # Invalid inputs must be rejected before
            # Turnstile verification and quota reservation
            self.mock_turnstile.assert_not_called()
            mock_limit.assert_not_called()


    def test_03_secure_error_handling(self):

        with (
            patch(
                "routes.analyze.reserve_analysis",
                return_value=True
            ) as mock_limit,

            patch(
                "routes.analyze.get_knowledge_context",
                side_effect=RuntimeError(
                    "Sensitive internal error"
                )
            ),

            patch(
                "routes.analyze.run_all_agents"
            ) as mock_agents,

            patch(
                "routes.analyze.generate_moderator_report"
            ) as mock_moderator,

            patch(
                "routes.analyze.decisions_collection"
            ) as mock_database
        ):

            with app.test_client() as client:

                response = client.post(
                    "/api/analyze",
                    json={
                        "decision": "Test secure errors",
                        "turnstile_token": "mock-valid-token"
                    }
                )

            data = response.get_json()

            self.assertEqual(
                response.status_code,
                500
            )

            self.assertFalse(data["success"])

            self.assertNotIn(
                "Sensitive internal error",
                data["error"]
            )

            self.mock_turnstile.assert_called_once_with(
                "mock-valid-token"
            )

            mock_limit.assert_called_once()
            mock_agents.assert_not_called()
            mock_moderator.assert_not_called()
            mock_database.insert_one.assert_not_called()


if __name__ == "__main__":

    unittest.main(verbosity=2)
