import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI, APIStatusError

load_dotenv(Path(__file__).with_name(".env"))

def test_provider(name, api_key, base_url, model):
    print(f"\nTesting {name}...")
    print(f"Model: {model}")

    if not api_key or not model:
        print("FAILED: Missing API key or model.")
        return False

    try:
        client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=30.0,
            max_retries=0
        )

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": "Reply with only: Connection successful"
                }
            ]
        )

        result = response.choices[0].message.content

        if not result:
            print("FAILED: Empty AI response.")
            return False

        print(f"Response: {result}")
        print("STATUS: SUCCESS")
        return True

    except APIStatusError as e:
        print(f"STATUS: FAILED - HTTP {e.status_code}")
        return False

    except Exception as e:
        print(f"STATUS: FAILED - {type(e).__name__}")
        return False


results = {}

# Test Groq - Expert Agent Model
results["Groq Expert Model"] = test_provider(
    name="Groq Expert Model",
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
    model=os.getenv("GROQ_MODEL")
)

# Test Groq - Moderator Model
results["Groq Moderator Model"] = test_provider(
    name="Groq Moderator Model",
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
    model=os.getenv("GROQ_MODERATOR_MODEL")
)

# Test Google Gemini
results["Google Gemini"] = test_provider(
    name="Google Gemini",
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    model=os.getenv("GEMINI_MODEL")
)

# Test Cloudflare Workers AI
account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")

results["Cloudflare Workers AI"] = test_provider(
    name="Cloudflare Workers AI",
    api_key=os.getenv("CLOUDFLARE_API_TOKEN"),
    base_url=f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1",
    model=os.getenv("CLOUDFLARE_MODEL")
)

# Final summary
print("\n" + "=" * 45)
print("WARROOM-AI - CONNECTION TEST SUMMARY")
print("=" * 45)

for provider, status in results.items():
    print(f"{provider}: {'PASS' if status else 'FAIL'}")

print("=" * 45)
print(f"Passed: {sum(results.values())}/{len(results)}")
