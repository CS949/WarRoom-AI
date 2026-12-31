import os
import logging
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, APIError


load_dotenv(Path(__file__).resolve().parents[1] / ".env")

logger = logging.getLogger(__name__)


def get_provider_config(provider, is_moderator=False):

    if provider == "groq":
        return {
            "api_key": os.getenv("GROQ_API_KEY"),
            "base_url": "https://api.groq.com/openai/v1",
            "model": os.getenv(
                "GROQ_MODERATOR_MODEL"
                if is_moderator
                else "GROQ_MODEL"
            )
        }

    if provider == "gemini":
        return {
            "api_key": os.getenv("GEMINI_API_KEY"),
            "base_url": (
                "https://generativelanguage.googleapis.com"
                "/v1beta/openai/"
            ),
            "model": os.getenv("GEMINI_MODEL")
        }

    if provider == "cloudflare":

        account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")

        if not account_id:
            return None

        return {
            "api_key": os.getenv("CLOUDFLARE_API_TOKEN"),
            "base_url": (
                "https://api.cloudflare.com/client/v4/accounts/"
                f"{account_id}/ai/v1"
            ),
            "model": os.getenv("CLOUDFLARE_MODEL")
        }

    return None


def generate_ai_response(messages, is_moderator=False):

    provider_order = os.getenv(
        "AI_PROVIDER_ORDER",
        "groq,gemini,cloudflare"
    ).split(",")

    for provider in provider_order:

        provider = provider.strip().lower()

        config = get_provider_config(
            provider,
            is_moderator
        )

        if not config:
            continue

        if not config["api_key"] or not config["model"]:

            print(
                f"[AI Router] {provider}: "
                "Missing configuration"
            )

            continue

        try:

            print(
                f"[AI Router] Using {provider} "
                f"| Model: {config['model']}"
            )

            with OpenAI(
                api_key=config["api_key"],
                base_url=config["base_url"],
                timeout=25.0,
                max_retries=0
            ) as client:

                response = client.chat.completions.create(
                    model=config["model"],
                    messages=messages
                )

            if not response.choices:
                print(f"[AI Router] {provider}: No choices")
                continue

            content = response.choices[0].message.content

            if content and content.strip():

                print(f"[AI Router] {provider}: SUCCESS")

                return content.strip()

            print(f"[AI Router] {provider}: Empty response")

        except APIError as error:

            status = getattr(error, "status_code", None)

            logger.warning(
                "AI provider %s failed: %s (HTTP %s)",
                provider,
                type(error).__name__,
                status
            )

            print("[AI Router] Trying next provider...")

    raise RuntimeError(
        "All configured AI providers are currently unavailable. "
        "Please try again later."
    )
