import unittest

from unittest.mock import patch

from services.agents import run_agent

from services.consensus import (
    extract_stance,
    calculate_scores,
    get_stance_summary
)


def make_report(stance):

    return (

        "## Opinion\n\n"

        "The proposal requires evaluation.\n\n"

        "## Benefits\n\n"

        "- Potential business opportunity.\n\n"

        "## Risks\n\n"

        "- Financial and operational risks.\n\n"

        "## Recommendation\n\n"

        f"Stance: {stance}\n\n"

        "Follow the stated recommendation."

    )


def make_agents(stances):

    return {

        f"Agent {index + 1}": make_report(stance)

        for index, stance in enumerate(stances)

    }


class TestConsensus(unittest.TestCase):

    def test_01_unanimous_proceed(self):

        agents = make_agents(
            ["PROCEED"] * 8
        )

        self.assertEqual(

            calculate_scores(agents),

            (100, 0)

        )


    def test_02_unanimous_rejection(self):

        agents = make_agents(
            ["DO NOT PROCEED"] * 8
        )

        self.assertEqual(

            calculate_scores(agents),

            (100, 0)

        )


    def test_03_unanimous_conditional(self):

        agents = make_agents(
            ["CONDITIONAL"] * 8
        )

        self.assertEqual(

            calculate_scores(agents),

            (100, 0)

        )


    def test_04_seven_one_split(self):

        agents = make_agents(

            ["PROCEED"] * 7
            + ["CONDITIONAL"]

        )

        self.assertEqual(

            calculate_scores(agents),

            (75, 25)

        )


    def test_05_five_three_split(self):

        agents = make_agents(

            ["PROCEED"] * 5
            + ["CONDITIONAL"] * 3

        )

        self.assertEqual(

            calculate_scores(agents),

            (46, 54)

        )


    def test_06_even_board_split(self):

        agents = make_agents(

            ["PROCEED"] * 4
            + ["DO NOT PROCEED"] * 4

        )

        self.assertEqual(

            calculate_scores(agents),

            (43, 57)

        )


    def test_07_four_different_stances(self):

        agents = make_agents(

            ["PROCEED"] * 2

            + ["CONDITIONAL"] * 2

            + ["DO NOT PROCEED"] * 2

            + ["INSUFFICIENT INFORMATION"] * 2

        )

        self.assertEqual(

            calculate_scores(agents),

            (14, 86)

        )


    def test_08_missing_or_invalid_stance(self):

        agents = make_agents(
            ["PROCEED"] * 7
        )

        agents["Agent 8"] = (
            "## Recommendation\n"
            "Further evaluation is needed."
        )

        self.assertEqual(

            calculate_scores(agents),

            (None, None)

        )

        agents["Agent 8"] = make_report(
            "INVALID POSITION"
        )

        self.assertEqual(

            calculate_scores(agents),

            (None, None)

        )


    def test_09_empty_or_insufficient_agents(self):

        for agents in (
            None,
            {},
            [],
            make_agents(["PROCEED"])
        ):

            with self.subTest(agents=agents):

                self.assertEqual(

                    calculate_scores(agents),

                    (None, None)

                )


    def test_10_stance_extraction(self):

        cases = [

            (
                "## Recommendation\n\n"
                "Stance: PROCEED",

                "PROCEED"
            ),

            (
                "## Recommendation\n\n"
                "**Stance: CONDITIONAL**",

                "CONDITIONAL"
            ),

            (
                "## Recommendation\n\n"
                "**Stance:** do not proceed",

                "DO NOT PROCEED"
            ),

            (
                "## Recommendation\n\n"
                "Stance: INSUFFICIENT INFORMATION",

                "INSUFFICIENT INFORMATION"
            ),

            (
                "## Opinion\n"
                "Stance: PROCEED\n\n"
                "## Recommendation\n"
                "Further research needed.",

                None
            )

        ]

        for report, expected in cases:

            with self.subTest(report=report):

                self.assertEqual(

                    extract_stance(report),

                    expected

                )


    def test_11_stance_summary(self):

        agents = make_agents(

            ["PROCEED"] * 3

            + ["CONDITIONAL"] * 2

            + ["DO NOT PROCEED"]

            + ["INSUFFICIENT INFORMATION"]

        )

        agents["Agent 8"] = (
            "No explicit stance available."
        )

        expected = {

            "PROCEED": 3,

            "CONDITIONAL": 2,

            "DO NOT PROCEED": 1,

            "INSUFFICIENT INFORMATION": 1,

            "UNKNOWN": 1

        }

        self.assertEqual(

            get_stance_summary(agents),

            expected

        )


    @patch(
        "services.agents.generate_ai_response"
    )
    def test_12_agent_stance_integration(
        self,
        mock_router
    ):

        mock_router.return_value = make_report(
            "CONDITIONAL"
        )

        report = run_agent(

            "CFO Agent",

            "Launch an EV business",

            "Limited initial funding"

        )

        self.assertEqual(

            extract_stance(report),

            "CONDITIONAL"

        )

        mock_router.assert_called_once()

        messages = (
            mock_router.call_args.kwargs[
                "messages"
            ]
        )

        system_prompt = messages[0]["content"]

        for stance in (

            "PROCEED",

            "CONDITIONAL",

            "DO NOT PROCEED",

            "INSUFFICIENT INFORMATION"

        ):

            self.assertIn(

                stance,

                system_prompt

            )


    def test_13_unanimous_uncertainty(self):

        agents = make_agents(

            ["INSUFFICIENT INFORMATION"] * 8

        )

        self.assertEqual(

            calculate_scores(agents),

            (100, 0)

        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
