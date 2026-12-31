import os

from pathlib import Path

import httpx

from dotenv import load_dotenv


load_dotenv(
    Path(__file__).resolve().parents[1] / ".env"
)


TURNSTILE_VERIFY_URL = (
    "https://challenges.cloudflare.com"
    "/turnstile/v0/siteverify"
)


TEST_SECRET_KEY = "1x" + ("0" * 31) + "AA"


TEST_SECRET_KEYS = {
    TEST_SECRET_KEY,
    "2x" + ("0" * 31) + "AA",
    "3x" + ("0" * 31) + "AA"
}


def verify_turnstile(token):

    # Reject missing or invalid tokens
    if not isinstance(token, str):
        return False

    if not token.strip() or len(token) > 2048:
        return False

    # Load environment configuration
    mode = os.getenv(
        "TURNSTILE_MODE", "production"
    ).strip().lower()

    secret_key = os.getenv(
        "TURNSTILE_SECRET_KEY", ""
    ).strip()

    expected_hostname = os.getenv(
        "TURNSTILE_EXPECTED_HOSTNAME", ""
    ).strip().lower()

    expected_action = os.getenv(
        "TURNSTILE_EXPECTED_ACTION", "analyze"
    ).strip()

    # Validate configuration
    if mode not in {"local", "production"}:
        raise RuntimeError(
            "Invalid Turnstile mode"
        )

    if not secret_key:
        raise RuntimeError(
            "Turnstile secret is missing"
        )

    # Prevent dummy credentials in production mode
    if mode == "production":

        if secret_key in TEST_SECRET_KEYS:
            raise RuntimeError(
                "Turnstile test key is not allowed in production"
            )

        if not expected_hostname or not expected_action:
            raise RuntimeError(
                "Missing production Turnstile configuration"
            )

    # Local testing must use the official dummy secret
    elif secret_key != TEST_SECRET_KEY:

        raise RuntimeError(
            "Invalid local Turnstile configuration"
        )

    # Verify token with Cloudflare
    try:

        response = httpx.post(
            TURNSTILE_VERIFY_URL,
            data={
                "secret": secret_key,
                "response": token
            },
            timeout=5.0
        )

        response.raise_for_status()

        result = response.json()

    except (httpx.HTTPError, ValueError):

        raise RuntimeError(
            "Turnstile verification service unavailable"
        ) from None

    # Validate Cloudflare response format
    if not isinstance(result, dict):

        print(
            "[Turnstile] Invalid response format",
            flush=True
        )

        return False

    # Safe diagnostic logging
    print("=" * 50, flush=True)

    print(
        "CLOUDFLARE TURNSTILE VERIFICATION",
        flush=True
    )

    print("Mode:", mode, flush=True)

    print(
        "Success:",
        result.get("success"),
        flush=True
    )

    print(
        "Error codes:",
        result.get("error-codes", []),
        flush=True
    )

    print(
        "Received hostname:",
        result.get("hostname"),
        flush=True
    )

    print(
        "Expected hostname:",
        expected_hostname,
        flush=True
    )

    print(
        "Received action:",
        result.get("action"),
        flush=True
    )

    print(
        "Expected action:",
        expected_action,
        flush=True
    )

    print("=" * 50, flush=True)

    # Reject unsuccessful verification
    if result.get("success") is not True:

        print(
            "[Turnstile] Cloudflare rejected token",
            flush=True
        )

        return False

    # Allow official dummy verification in local mode
    if mode == "local":

        print(
            "[Turnstile] Local test verification successful",
            flush=True
        )

        return True

    # Validate real verification hostname
    if result.get("hostname") != expected_hostname:

        print(
            "[Turnstile] Hostname mismatch",
            flush=True
        )

        return False

    # Validate verification action
    if result.get("action") != expected_action:

        print(
            "[Turnstile] Action mismatch",
            flush=True
        )

        return False

    print(
        "[Turnstile] Verification successful",
        flush=True
    )

    return True
