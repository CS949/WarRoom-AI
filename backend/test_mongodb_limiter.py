import os

from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch, MagicMock
from uuid import uuid4

from services.database import decisions_collection
from services.rate_limiter import reserve_analysis


def test_mongodb_limiter():

    print("=" * 50)
    print("WARROOM-AI - MONGODB RATE LIMITER TEST")
    print("=" * 50)

    database = decisions_collection.database

    # Create a separate temporary test collection
    test_collection_name = (
        "test_analysis_limits_" + uuid4().hex
    )

    test_collection = database[
        test_collection_name
    ]

    mock_collection = MagicMock()

    mock_collection.database.__getitem__.return_value = (
        test_collection
    )

    today = datetime.now(
        timezone.utc
    ).date().isoformat()

    try:

        with (
            patch(
                "services.rate_limiter.decisions_collection",
                mock_collection
            ),

            patch.dict(
                os.environ,
                {"DAILY_ANALYSIS_LIMIT": "3"}
            )
        ):

            print("\nTemporary daily limit: 3")
            print("-" * 50)

            results = []

            for attempt in range(1, 6):

                allowed = reserve_analysis()

                results.append(allowed)

                print(
                    f"Attempt {attempt}: "
                    f"{'ALLOWED' if allowed else 'BLOCKED'}"
                )

            record = test_collection.find_one({
                "_id": today
            })

            expected = [
                True,
                True,
                True,
                False,
                False
            ]

            sequential_pass = results == expected

            counter_pass = (
                record is not None
                and record.get("count") == 3
            )

            print("\nSEQUENTIAL TEST RESULTS")
            print("-" * 50)

            print(
                "Daily limit enforcement:",
                "PASS" if sequential_pass else "FAIL"
            )

            print(
                "MongoDB counter:",
                "PASS" if counter_pass else "FAIL"
            )

            print(
                "Saved counter:",
                record.get("count") if record else None
            )

            # Reset only the temporary test collection
            test_collection.delete_many({})

            print("\nCONCURRENT REQUEST TEST")
            print("-" * 50)

            # Simulate ten simultaneous requests
            with ThreadPoolExecutor(
                max_workers=10
            ) as executor:

                concurrent_results = list(
                    executor.map(
                        lambda _: reserve_analysis(),
                        range(10)
                    )
                )

            allowed_count = sum(concurrent_results)

            blocked_count = (
                len(concurrent_results)
                - allowed_count
            )

            final_record = test_collection.find_one({
                "_id": today
            })

            concurrency_pass = (
                allowed_count == 3
                and blocked_count == 7
                and final_record is not None
                and final_record.get("count") == 3
            )

            print("Concurrent requests: 10")
            print("Allowed:", allowed_count)
            print("Blocked:", blocked_count)

            print(
                "Concurrency protection:",
                "PASS" if concurrency_pass else "FAIL"
            )

            print("\nFINAL TEST SUMMARY")
            print("=" * 50)

            tests = [
                sequential_pass,
                counter_pass,
                concurrency_pass
            ]

            print("AI requests made: 0")

            print(
                f"Passed: {sum(tests)}/{len(tests)}"
            )

            assert all(tests), (
                "MongoDB rate limiter test failed"
            )

    finally:

        # Remove only our temporary test collection
        test_collection.drop()

        print("Temporary test collection removed.")
        print("=" * 50)


if __name__ == "__main__":

    test_mongodb_limiter()
