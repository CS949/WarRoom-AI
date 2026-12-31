import unittest

from unittest.mock import patch

from app import app

from services.agent_runner import EXPECTED_AGENTS

from services.consensus import SCORING_METHOD


def make_board(stances):

    return {

        name: (

            "## Opinion\n\n"

            "The proposal requires evaluation.\n\n"

            "## Benefits\n\n"

            "- Potential business opportunity.\n\n"

            "## Risks\n\n"

            "- Financial uncertainty.\n\n"

            "## Recommendation\n\n"

            f"Stance: {stance}\n\n"

            "Follow the stated recommendation."

        )

        for name, stance in zip(
            EXPECTED_AGENTS,
            stances
        )

    }


class TestScoringIntegration(unittest.TestCase):

    def start_mock(self, target, **kwargs):

        patcher = patch(target, **kwargs)

        mock = patcher.start()

        self.addCleanup(patcher.stop)

        return mock


    def setUp(self):

        self.client = app.test_client()

        self.start_mock(

            "routes.analyze.verify_turnstile",

            return_value=True

        )

        self.start_mock(

            "routes.analyze.reserve_analysis",

            return_value=True

        )

        self.start_mock(

            "routes.analyze.get_knowledge_context",

            return_value="Mock knowledge context"

        )

        self.mock_agents = self.start_mock(

            "routes.analyze.run_all_agents"

        )

        self.mock_moderator = self.start_mock(

            "routes.analyze.generate_moderator_report",

            return_value="Mock moderator report"

        )

        self.mock_database = self.start_mock(

            "routes.analyze.decisions_collection"

        )

        self.mock_history_database = self.start_mock(

            "routes.history.decisions_collection"

        )


    def submit_analysis(self, **extra):

        return self.client.post(

            "/api/analyze",

            json={

                "decision": "Launch rural EV charging stations",

                "turnstile_token": "mock-token",

                **extra

            }

        )


    def test_01_complete_scoring_response(self):

        self.mock_agents.return_value = make_board(

            ["PROCEED"] * 2

            + ["CONDITIONAL"] * 5

            + ["DO NOT PROCEED"]

        )

        response = self.submit_analysis()

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        self.assertTrue(data["success"])

        self.assertTrue(data["scoring_available"])

        self.assertEqual(data["agent_count"], 8)

        self.assertEqual(data["consensus_score"], 39)

        self.assertEqual(data["conflict_score"], 61)

        self.assertEqual(

            data["scoring_method"],

            SCORING_METHOD

        )

        self.assertEqual(

            data["stance_summary"],

            {

                "PROCEED": 2,

                "CONDITIONAL": 5,

                "DO NOT PROCEED": 1,

                "INSUFFICIENT INFORMATION": 0,

                "UNKNOWN": 0

            }

        )

        self.assertEqual(

            len(data["agent_stances"]),

            8

        )

        self.mock_moderator.assert_called_once()

        self.mock_database.insert_one.assert_called_once()


    def test_02_database_metadata_saved(self):

        self.mock_agents.return_value = make_board(

            ["CONDITIONAL"] * 8

        )

        response = self.submit_analysis()

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        saved_record = (

            self.mock_database.insert_one.call_args.args[0]

        )

        for field in (

            "scoring_method",

            "stance_summary",

            "agent_stances",

            "scoring_available",

            "agent_count",

            "consensus_score",

            "conflict_score"

        ):

            self.assertEqual(

                saved_record[field],

                data[field]

            )

        self.assertEqual(

            saved_record["consensus_score"],

            100

        )

        self.assertTrue(saved_record["session_id"])

        self.assertNotIn("session_id", data)


    def test_03_missing_stance_scores_unavailable(self):

        board = make_board(

            ["CONDITIONAL"] * 8

        )

        board["CFO Agent"] = (

            "## Recommendation\n\n"

            "More financial information is needed."

        )

        self.mock_agents.return_value = board

        response = self.submit_analysis()

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        self.assertFalse(data["scoring_available"])

        self.assertIsNone(data["consensus_score"])

        self.assertIsNone(data["conflict_score"])

        self.assertEqual(

            data["agent_stances"]["CFO Agent"],

            "UNKNOWN"

        )

        self.assertEqual(

            data["stance_summary"]["UNKNOWN"],

            1

        )

        self.assertEqual(data["agent_count"], 8)

        self.mock_database.insert_one.assert_called_once()


    def test_04_incomplete_board_rejected(self):

        board = make_board(

            ["PROCEED"] * 8

        )

        del board["Ethics Agent"]

        self.mock_agents.return_value = board

        response = self.submit_analysis()

        self.assertEqual(response.status_code, 500)

        self.assertFalse(

            response.get_json()["success"]

        )

        self.mock_moderator.assert_not_called()

        self.mock_database.insert_one.assert_not_called()


    def test_05_unexpected_agent_rejected(self):

        board = make_board(

            ["CONDITIONAL"] * 8

        )

        board["Unknown Agent"] = "Unexpected report."

        self.mock_agents.return_value = board

        response = self.submit_analysis()

        self.assertEqual(response.status_code, 500)

        self.mock_moderator.assert_not_called()

        self.mock_database.insert_one.assert_not_called()


    def test_06_client_score_override_blocked(self):

        self.mock_agents.return_value = make_board(

            ["PROCEED"] * 4

            + ["DO NOT PROCEED"] * 4

        )

        response = self.submit_analysis(

            consensus_score=100,

            conflict_score=0,

            scoring_method="fake_method",

            stance_summary={

                "PROCEED": 8

            },

            session_id="fake-session"

        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        self.assertEqual(data["consensus_score"], 43)

        self.assertEqual(data["conflict_score"], 57)

        self.assertEqual(

            data["scoring_method"],

            SCORING_METHOD

        )

        self.assertEqual(

            data["stance_summary"]["PROCEED"],

            4

        )

        saved_record = (

            self.mock_database.insert_one.call_args.args[0]

        )

        self.assertNotEqual(

            saved_record["session_id"],

            "fake-session"

        )


    def test_07_legacy_and_current_history(self):

        with self.client.session_transaction() as sess:

            sess["session_id"] = "test-session"

        records = [

            {

                "decision": "New decision",

                "consensus_score": 100,

                "conflict_score": 0,

                "scoring_method": SCORING_METHOD,

                "scoring_available": True,

                "agent_count": 8,

                "stance_summary": {

                    "CONDITIONAL": 8

                }

            },

            {

                "decision": "Old decision",

                "consensus_score": 62,

                "conflict_score": 38

            }

        ]

        cursor = (

            self.mock_history_database.find.return_value

        )

        cursor.sort.return_value.limit.return_value = (

            records

        )

        response = self.client.get("/api/history")

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        self.assertTrue(data[0]["scoring_available"])

        self.assertEqual(

            data[0]["scoring_method"],

            SCORING_METHOD

        )

        self.assertEqual(

            data[1]["scoring_method"],

            "legacy_unversioned"

        )

        self.assertFalse(data[1]["scoring_available"])

        self.assertEqual(data[1]["consensus_score"], 62)

        query = (

            self.mock_history_database.find.call_args.args[0]

        )

        self.assertEqual(

            query,

            {"session_id": "test-session"}

        )


    def test_08_history_unavailable_scores(self):

        with self.client.session_transaction() as sess:

            sess["session_id"] = "test-session"

        cursor = (

            self.mock_history_database.find.return_value

        )

        cursor.sort.return_value.limit.return_value = [

            {

                "decision": "Incomplete stance information",

                "consensus_score": None,

                "conflict_score": None,

                "scoring_method": SCORING_METHOD,

                "scoring_available": False,

                "agent_count": 8

            }

        ]

        response = self.client.get("/api/history")

        self.assertEqual(response.status_code, 200)

        record = response.get_json()[0]

        self.assertFalse(record["scoring_available"])

        self.assertIsNone(record["consensus_score"])

        self.assertIsNone(record["conflict_score"])


if __name__ == "__main__":

    unittest.main(verbosity=2)
