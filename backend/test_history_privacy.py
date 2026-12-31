from uuid import uuid4

from unittest.mock import patch

from app import app

from services.database import decisions_collection

from services.agent_runner import EXPECTED_AGENTS

from services.consensus import SCORING_METHOD


def test_history_privacy():

    print("=" * 55)
    print("WARROOM-AI - PRIVATE HISTORY TEST")
    print("=" * 55)

    database = decisions_collection.database

    test_collection_name = (
        "test_history_privacy_" + uuid4().hex
    )

    test_collection = database[
        test_collection_name
    ]

    results = []

    def check(name, condition):

        passed = bool(condition)

        results.append(passed)

        print(
            f"{name}: "
            f"{'PASS' if passed else 'FAIL'}"
        )

    # Complete eight-member mock board
    mock_agents = {

        name: (
            "## Opinion\n\n"
            "Further evaluation is required.\n\n"
            "## Benefits\n\n"
            "- Potential growth.\n\n"
            "## Risks\n\n"
            "- Financial uncertainty.\n\n"
            "## Recommendation\n\n"
            "Stance: CONDITIONAL\n\n"
            "Conduct a limited pilot."
        )

        for name in EXPECTED_AGENTS

    }

    try:

        # Simulate existing unassigned record
        test_collection.insert_one({

            "decision": "Old unassigned decision",

            "consensus_score": 50,

            "conflict_score": 50

        })

        with (

            patch(
                "routes.analyze.decisions_collection",
                test_collection
            ),

            patch(
                "routes.history.decisions_collection",
                test_collection
            ),

            patch(
                "routes.analyze.verify_turnstile",
                return_value=True
            ),

            patch(
                "routes.analyze.reserve_analysis",
                return_value=True
            ),

            patch(
                "routes.analyze.get_knowledge_context",
                return_value="Mock knowledge context"
            ),

            patch(
                "routes.analyze.run_all_agents",
                return_value=mock_agents
            ),

            patch(
                "routes.analyze.generate_moderator_report",
                return_value="Mock moderator report"
            )

        ):

            visitor_a = app.test_client()

            visitor_b = app.test_client()

            visitor_c = app.test_client()

            # New visitor history
            response = visitor_c.get("/api/history")

            check(

                "New visitor has empty history",

                response.status_code == 200

                and response.get_json() == []

            )

            # Visitor A submits analysis
            response_a = visitor_a.post(

                "/api/analyze",

                json={

                    "decision": "Visitor A decision",

                    "turnstile_token": "mock-token"

                }

            )

            check(

                "Visitor A analysis saved",

                response_a.status_code == 200

            )

            # Visitor B submits analysis
            response_b = visitor_b.post(

                "/api/analyze",

                json={

                    "decision": "Visitor B decision",

                    "turnstile_token": "mock-token"

                }

            )

            check(

                "Visitor B analysis saved",

                response_b.status_code == 200

            )

            # Retrieve independent session identities
            with visitor_a.session_transaction() as sess:

                session_a = sess.get("session_id")

            with visitor_b.session_transaction() as sess:

                session_b = sess.get("session_id")

            check(

                "Visitors have unique session IDs",

                bool(session_a)

                and bool(session_b)

                and session_a != session_b

            )

            # Verify actual MongoDB ownership
            record_a = test_collection.find_one({

                "decision": "Visitor A decision"

            })

            record_b = test_collection.find_one({

                "decision": "Visitor B decision"

            })

            check(

                "MongoDB ownership correctly assigned",

                record_a is not None

                and record_b is not None

                and record_a.get("session_id") == session_a

                and record_b.get("session_id") == session_b

            )

            # Retrieve private histories
            history_a_response = visitor_a.get(
                "/api/history"
            )

            history_b_response = visitor_b.get(
                "/api/history"
            )

            history_a = history_a_response.get_json()

            history_b = history_b_response.get_json()

            # Validate complete history API fields
            expected_summary = {

                "PROCEED": 0,

                "CONDITIONAL": 8,

                "DO NOT PROCEED": 0,

                "INSUFFICIENT INFORMATION": 0,

                "UNKNOWN": 0

            }

            expected_fields = {

                "consensus_score": 100,

                "conflict_score": 0,

                "scoring_method": SCORING_METHOD,

                "scoring_available": True,

                "stance_summary": expected_summary,

                "agent_count": 8

            }

            expected_a = [{

                "decision": "Visitor A decision",

                **expected_fields

            }]

            expected_b = [{

                "decision": "Visitor B decision",

                **expected_fields

            }]

            check(

                "Visitor A can only access own history",

                history_a_response.status_code == 200

                and history_a == expected_a

            )

            check(

                "Visitor B can only access own history",

                history_b_response.status_code == 200

                and history_b == expected_b

            )

            # Attempt external session override
            forged_response = visitor_a.get(

                "/api/history",

                query_string={

                    "session_id": session_b

                }

            )

            check(

                "External session ID override blocked",

                forged_response.status_code == 200

                and forged_response.get_json() == expected_a

            )

            check(

                "Session ID hidden from analysis JSON",

                "session_id" not in (
                    response_a.get_json() or {}
                )

                and "session_id" not in (
                    response_b.get_json() or {}
                )

            )

            # Anonymous visitor remains isolated
            response_c = visitor_c.get("/api/history")

            check(

                "Unassigned and private records hidden",

                response_c.status_code == 200

                and response_c.get_json() == []

            )

            check(

                "Private response cache protection",

                response_a.headers.get(
                    "Cache-Control"
                ) == "no-store"

                and history_a_response.headers.get(
                    "Cache-Control"
                ) == "no-store"

            )

            # Verify new scoring metadata persistence
            check(

                "Scoring metadata saved in MongoDB",

                record_a is not None

                and record_a.get("scoring_method")
                == SCORING_METHOD

                and record_a.get("stance_summary")
                == expected_summary

                and record_a.get("scoring_available")
                is True

                and record_a.get("agent_count") == 8

                and record_a.get("agent_stances") == {

                    name: "CONDITIONAL"

                    for name in EXPECTED_AGENTS

                }

            )

        print("-" * 55)

        print("AI requests made: 0")

        print("Daily analysis slots consumed: 0")

        print(
            f"Passed: {sum(results)}/{len(results)}"
        )

        assert all(results), (
            "Private history tests failed"
        )

    finally:

        # Remove only temporary testing collection
        test_collection.drop()

        print(
            "Temporary test collection removed."
        )

        print("=" * 55)


if __name__ == "__main__":

    test_history_privacy()
