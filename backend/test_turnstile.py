import os
import unittest

from unittest.mock import patch, MagicMock

import httpx

from app import app
from services.turnstile import verify_turnstile


LOCAL_ENV = {
    "TURNSTILE_MODE": "local",
    "TURNSTILE_SECRET_KEY":
        "1x0000000000000000000000000000000AA"
}

PRODUCTION_ENV = {
    "TURNSTILE_MODE": "production",
    "TURNSTILE_SECRET_KEY": "mock-production-secret",
    "TURNSTILE_EXPECTED_HOSTNAME":
        "warroom-ai.onvoroa.com",
    "TURNSTILE_EXPECTED_ACTION": "analyze"
}


class TestTurnstile(unittest.TestCase):

    @patch("services.turnstile.httpx.post")
    def test_01_missing_token(self, mock_post):

        self.assertFalse(verify_turnstile(""))
        self.assertFalse(verify_turnstile(None))
        self.assertFalse(verify_turnstile(123))

        mock_post.assert_not_called()


    @patch("services.turnstile.httpx.post")
    def test_02_oversized_token(self, mock_post):

        self.assertFalse(
            verify_turnstile("A" * 2049)
        )

        mock_post.assert_not_called()


    @patch.dict(os.environ, LOCAL_ENV)
    @patch("services.turnstile.httpx.post")
    def test_03_valid_local_token(self, mock_post):

        response = MagicMock()

        response.json.return_value = {
            "success": True,
            "hostname": "example.com"
        }

        mock_post.return_value = response

        self.assertTrue(
            verify_turnstile("XXXX.DUMMY.TOKEN.XXXX")
        )

        mock_post.assert_called_once()


    @patch.dict(os.environ, LOCAL_ENV)
    @patch("services.turnstile.httpx.post")
    def test_04_invalid_token(self, mock_post):

        response = MagicMock()

        response.json.return_value = {
            "success": False,
            "error-codes": ["invalid-input-response"]
        }

        mock_post.return_value = response

        self.assertFalse(
            verify_turnstile("invalid-token")
        )


    @patch.dict(os.environ, LOCAL_ENV)
    @patch("services.turnstile.httpx.post")
    def test_05_expired_or_duplicate_token(
        self, mock_post
    ):

        response = MagicMock()

        response.json.return_value = {
            "success": False,
            "error-codes": ["timeout-or-duplicate"]
        }

        mock_post.return_value = response

        self.assertFalse(
            verify_turnstile("expired-token")
        )


    @patch.dict(os.environ, LOCAL_ENV)
    @patch("services.turnstile.httpx.post")
    def test_06_verification_service_timeout(
        self, mock_post
    ):

        mock_post.side_effect = httpx.ReadTimeout(
            "Simulated timeout"
        )

        with self.assertRaises(RuntimeError):

            verify_turnstile("sample-token")


    @patch.dict(os.environ, PRODUCTION_ENV)
    @patch("services.turnstile.httpx.post")
    def test_07_valid_production_token(
        self, mock_post
    ):

        response = MagicMock()

        response.json.return_value = {
            "success": True,
            "hostname": "warroom-ai.onvoroa.com",
            "action": "analyze"
        }

        mock_post.return_value = response

        self.assertTrue(
            verify_turnstile("sample-token")
        )


    @patch.dict(os.environ, PRODUCTION_ENV)
    @patch("services.turnstile.httpx.post")
    def test_08_invalid_hostname(self, mock_post):

        response = MagicMock()

        response.json.return_value = {
            "success": True,
            "hostname": "wrong-domain.com",
            "action": "analyze"
        }

        mock_post.return_value = response

        self.assertFalse(
            verify_turnstile("sample-token")
        )


    @patch.dict(os.environ, PRODUCTION_ENV)
    @patch("services.turnstile.httpx.post")
    def test_09_invalid_action(self, mock_post):

        response = MagicMock()

        response.json.return_value = {
            "success": True,
            "hostname": "warroom-ai.onvoroa.com",
            "action": "wrong-action"
        }

        mock_post.return_value = response

        self.assertFalse(
            verify_turnstile("sample-token")
        )


    @patch.dict(os.environ, {
        **LOCAL_ENV,
        "TURNSTILE_MODE": "production"
    })
    @patch("services.turnstile.httpx.post")
    def test_10_production_rejects_test_key(
        self, mock_post
    ):

        with self.assertRaises(RuntimeError):

            verify_turnstile("sample-token")

        mock_post.assert_not_called()


    def test_11_invalid_token_blocks_analysis(self):

        with (
            patch(
                "routes.analyze.verify_turnstile",
                return_value=False
            ),

            patch(
                "routes.analyze.reserve_analysis"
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
                        "decision": "Test bot protection",
                        "turnstile_token": "invalid-token"
                    }
                )

            self.assertEqual(
                response.status_code, 403
            )

            mock_limit.assert_not_called()
            mock_agents.assert_not_called()
            mock_moderator.assert_not_called()
            mock_database.insert_one.assert_not_called()


    def test_12_valid_token_reaches_rate_limiter(self):

        with (
            patch(
                "routes.analyze.verify_turnstile",
                return_value=True
            ) as mock_verify,

            patch(
                "routes.analyze.reserve_analysis",
                return_value=False
            ) as mock_limit,

            patch(
                "routes.analyze.run_all_agents"
            ) as mock_agents
        ):

            with app.test_client() as client:

                response = client.post(
                    "/api/analyze",
                    json={
                        "decision": "Test verification",
                        "turnstile_token": "valid-token"
                    }
                )

            self.assertEqual(
                response.status_code, 429
            )

            mock_verify.assert_called_once_with(
                "valid-token"
            )

            mock_limit.assert_called_once()
            mock_agents.assert_not_called()


if __name__ == "__main__":

    unittest.main(verbosity=2)
