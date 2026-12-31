from unittest.mock import patch

from app import app


def test_validation():

    test_cases = [
        ("Missing decision", {}),
        ("Empty decision", {"decision": ""}),
        ("Whitespace decision", {"decision": "   "}),
        ("Numeric decision", {"decision": 12345}),
        ("Null decision", {"decision": None}),
        ("List decision", {"decision": ["test"]}),
        ("Invalid request structure", ["test"]),
        ("Excessive input length", {
            "decision": "A" * 2001
        })
    ]

    passed = 0

    print("=" * 50)
    print("WARROOM-AI - INPUT VALIDATION TEST")
    print("=" * 50)

    with app.test_client() as client:

        with (
            patch(
                "routes.analyze.run_all_agents",
                side_effect=AssertionError(
                    "Expert agents must not be called"
                )
            ) as mock_agents,

            patch(
                "routes.analyze.generate_moderator_report",
                side_effect=AssertionError(
                    "Moderator must not be called"
                )
            ) as mock_moderator,

            patch(
                "routes.analyze.decisions_collection"
            ) as mock_database,

            patch(
                "routes.analyze.get_knowledge_context",
                side_effect=AssertionError(
                    "Knowledge retrieval must not be called"
                )
            ) as mock_knowledge
        ):

            for name, payload in test_cases:

                response = client.post(
                    "/api/analyze",
                    json=payload
                )

                data = response.get_json() or {}

                success = (
                    response.status_code == 400
                    and data.get("success") is False
                )

                print(
                    f"{name}: "
                    f"{'PASS' if success else 'FAIL'} "
                    f"(HTTP {response.status_code})"
                )

                if success:
                    passed += 1

            # Test malformed JSON
            response = client.post(
                "/api/analyze",
                data="{invalid-json",
                content_type="application/json"
            )

            data = response.get_json() or {}

            success = (
                response.status_code == 400
                and data.get("success") is False
            )

            print(
                f"Malformed JSON: "
                f"{'PASS' if success else 'FAIL'} "
                f"(HTTP {response.status_code})"
            )

            if success:
                passed += 1

            print("-" * 50)

            # Ensure invalid requests do not reach AI or DB
            mock_agents.assert_not_called()
            mock_moderator.assert_not_called()
            mock_knowledge.assert_not_called()
            mock_database.insert_one.assert_not_called()

            print("AI requests made: 0")
            print("Database writes made: 0")

    total = len(test_cases) + 1

    print(f"Passed: {passed}/{total}")

    print("=" * 50)

    assert passed == total, "Validation tests failed"


if __name__ == "__main__":
    test_validation()
