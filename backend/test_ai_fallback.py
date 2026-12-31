import os
import unittest

from unittest.mock import patch, MagicMock

import httpx

from openai import APIStatusError

from services.ai_router import generate_ai_response


TEST_ENV = {
    "AI_PROVIDER_ORDER": "groq,gemini,cloudflare",

    "GROQ_API_KEY": "mock-groq-key",
    "GROQ_MODEL": "openai/gpt-oss-20b",
    "GROQ_MODERATOR_MODEL": "openai/gpt-oss-120b",

    "GEMINI_API_KEY": "mock-gemini-key",
    "GEMINI_MODEL": "gemini-3.5-flash-lite",

    "CLOUDFLARE_ACCOUNT_ID": "mock-account",
    "CLOUDFLARE_API_TOKEN": "mock-cloudflare-token",
    "CLOUDFLARE_MODEL": "@cf/openai/gpt-oss-20b"
}


MESSAGES = [
    {
        "role": "user",
        "content": "Test AI fallback"
    }
]


def create_api_error(status_code):

    request = httpx.Request(
        "POST",
        "https://example.com/test"
    )

    response = httpx.Response(
        status_code,
        request=request
    )

    return APIStatusError(
        f"Simulated HTTP {status_code}",
        response=response,
        body=None
    )


def mock_client(text=None, error=None):

    client = MagicMock()

    client.__enter__.return_value = client

    if error is not None:

        client.chat.completions.create.side_effect = error

    else:

        response = MagicMock()

        response.choices[0].message.content = text

        client.chat.completions.create.return_value = response

    return client


class TestAIFallback(unittest.TestCase):

    @patch.dict(os.environ, TEST_ENV)
    @patch("services.ai_router.OpenAI")
    def test_01_groq_success(self, mock_openai):

        mock_openai.return_value = mock_client(
            text="Groq successful"
        )

        result = generate_ai_response(MESSAGES)

        self.assertEqual(result, "Groq successful")
        self.assertEqual(mock_openai.call_count, 1)


    @patch.dict(os.environ, TEST_ENV)
    @patch("services.ai_router.OpenAI")
    def test_02_groq_rate_limit(self, mock_openai):

        mock_openai.side_effect = [
            mock_client(error=create_api_error(429)),
            mock_client(text="Gemini fallback successful")
        ]

        result = generate_ai_response(MESSAGES)

        self.assertEqual(
            result,
            "Gemini fallback successful"
        )

        self.assertEqual(mock_openai.call_count, 2)


    @patch.dict(os.environ, TEST_ENV)
    @patch("services.ai_router.OpenAI")
    def test_03_cloudflare_fallback(self, mock_openai):

        mock_openai.side_effect = [
            mock_client(error=create_api_error(429)),
            mock_client(error=create_api_error(503)),
            mock_client(text="Cloudflare fallback successful")
        ]

        result = generate_ai_response(MESSAGES)

        self.assertEqual(
            result,
            "Cloudflare fallback successful"
        )

        self.assertEqual(mock_openai.call_count, 3)


    @patch.dict(os.environ, TEST_ENV)
    @patch("services.ai_router.OpenAI")
    def test_04_all_providers_unavailable(self, mock_openai):

        mock_openai.side_effect = [
            mock_client(error=create_api_error(429)),
            mock_client(error=create_api_error(503)),
            mock_client(error=create_api_error(503))
        ]

        with self.assertRaises(RuntimeError):

            generate_ai_response(MESSAGES)

        self.assertEqual(mock_openai.call_count, 3)


    @patch.dict(os.environ, TEST_ENV)
    @patch("services.ai_router.OpenAI")
    def test_05_moderator_model(self, mock_openai):

        client = mock_client(
            text="Moderator successful"
        )

        mock_openai.return_value = client

        result = generate_ai_response(
            MESSAGES,
            is_moderator=True
        )

        self.assertEqual(
            result,
            "Moderator successful"
        )

        model_used = (
            client.chat.completions.create
            .call_args.kwargs["model"]
        )

        self.assertEqual(
            model_used,
            "openai/gpt-oss-120b"
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
