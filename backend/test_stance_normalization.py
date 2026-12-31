import unittest

from unittest.mock import patch

from services.agents import (
    normalize_agent_response,
    run_agent
)

from services.consensus import (
    VALID_STANCES,
    extract_stance,
    calculate_scores
)


class TestStanceNormalization(unittest.TestCase):

    def test_01_actual_sustainability_format(self):

        report = (
            "## Opinion\n\n"
            "The proposal has sustainability benefits.\n\n"
            "## Benefits\n\n"
            "- Renewable energy.\n\n"
            "## Risks\n\n"
            "- Uncertain demand.\n\n"
            "## Recommendation\n\n"
            "CONDITIONAL  \n"
            "Proceed only after a focused market study."
        )

        normalized = normalize_agent_response(report)

        self.assertIn(
            "Stance: CONDITIONAL",
            normalized
        )

        self.assertEqual(
            extract_stance(normalized),
            "CONDITIONAL"
        )


    def test_02_all_supported_standalone_stances(self):

        for stance in VALID_STANCES:

            with self.subTest(stance=stance):

                report = (
                    "## Recommendation\n\n"
                    f"{stance}\n\n"
                    "Further explanation."
                )

                normalized = normalize_agent_response(
                    report
                )

                self.assertEqual(
                    extract_stance(normalized),
                    stance
                )


    def test_03_lowercase_stance(self):

        report = (
            "## Recommendation\n\n"
            "conditional\n\n"
            "Conduct a limited pilot."
        )

        normalized = normalize_agent_response(report)

        self.assertEqual(
            extract_stance(normalized),
            "CONDITIONAL"
        )


    def test_04_bold_standalone_stance(self):

        report = (
            "## Recommendation\n\n"
            "**DO NOT PROCEED**\n\n"
            "The risks are unacceptable."
        )

        normalized = normalize_agent_response(report)

        self.assertEqual(
            extract_stance(normalized),
            "DO NOT PROCEED"
        )


    def test_05_valid_stance_format_preserved(self):

        report = (
            "## Recommendation\n\n"
            "Stance: CONDITIONAL\n\n"
            "Conduct a limited pilot."
        )

        normalized = normalize_agent_response(report)

        self.assertEqual(normalized, report)


    def test_06_missing_stance_not_inferred(self):

        report = (
            "## Recommendation\n\n"
            "Proceed only after conducting a market study."
        )

        normalized = normalize_agent_response(report)

        self.assertIsNone(
            extract_stance(normalized)
        )


    def test_07_invalid_stance_not_normalized(self):

        report = (
            "## Recommendation\n\n"
            "MAYBE\n\n"
            "Additional evaluation is needed."
        )

        normalized = normalize_agent_response(report)

        self.assertIsNone(
            extract_stance(normalized)
        )


    def test_08_stance_outside_recommendation_ignored(self):

        report = (
            "## Opinion\n\n"
            "PROCEED\n\n"
            "## Recommendation\n\n"
            "Additional evaluation is required."
        )

        normalized = normalize_agent_response(report)

        self.assertIsNone(
            extract_stance(normalized)
        )


    def test_09_duplicate_recommendation_rejected(self):

        report = (
            "## Recommendation\n\n"
            "PROCEED\n\n"
            "## Recommendation\n\n"
            "CONDITIONAL"
        )

        normalized = normalize_agent_response(report)

        self.assertIsNone(
            extract_stance(normalized)
        )


    @patch("services.agents.generate_ai_response")
    def test_10_agent_integration(self, mock_router):

        mock_router.return_value = (
            "## Recommendation\n\n"
            "CONDITIONAL\n\n"
            "Conduct a limited pilot."
        )

        report = run_agent(
            "Sustainability Agent",
            "Launch solar-powered EV charging stations"
        )

        self.assertEqual(
            extract_stance(report),
            "CONDITIONAL"
        )

        mock_router.assert_called_once()


    def test_11_unanimous_conditional_board(self):

        agents = {}

        for index in range(8):

            if index == 6:

                report = (
                    "## Recommendation\n\n"
                    "CONDITIONAL  \n"
                    "Validate environmental feasibility."
                )

            else:

                report = (
                    "## Recommendation\n\n"
                    "Stance: CONDITIONAL\n\n"
                    "Conduct a limited pilot."
                )

            agents[f"Agent {index + 1}"] = (
                normalize_agent_response(report)
            )

        self.assertEqual(
            calculate_scores(agents),
            (100, 0)
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
