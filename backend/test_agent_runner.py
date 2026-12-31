import unittest

from unittest.mock import patch

from services.agent_runner import (
    AGENT_ROLES,
    EXPECTED_AGENTS,
    EXPECTED_AGENT_COUNT,
    validate_board_reports,
    run_all_agents
)


class TestAgentRunner(unittest.TestCase):

    def setUp(self):

        self.decision = (
            "Launch solar-powered EV charging "
            "stations in rural India"
        )

        self.context = (
            "Initial funding and infrastructure "
            "availability require evaluation."
        )

        self.report = (

            "## Opinion\n\n"

            "Further evaluation is required.\n\n"

            "## Benefits\n\n"

            "- Potential business opportunities.\n\n"

            "## Risks\n\n"

            "- Financial uncertainty.\n\n"

            "## Recommendation\n\n"

            "Stance: CONDITIONAL\n\n"

            "Conduct a limited pilot."

        )

        self.expected_names = {

            "CEO Agent",

            "CFO Agent",

            "CTO Agent",

            "Marketing Agent",

            "Legal Agent",

            "Risk Agent",

            "Sustainability Agent",

            "Ethics Agent"

        }


    def test_01_expected_eight_agents(self):

        self.assertEqual(
            EXPECTED_AGENT_COUNT,
            8
        )

        self.assertEqual(

            set(EXPECTED_AGENTS),

            self.expected_names

        )


    @patch(
        "services.agent_runner.run_agent"
    )
    def test_02_all_agents_executed(
        self,
        mock_agent
    ):

        mock_agent.return_value = self.report

        results = run_all_agents(

            self.decision,

            self.context

        )

        self.assertEqual(

            mock_agent.call_count,

            8

        )

        self.assertEqual(

            set(results.keys()),

            self.expected_names

        )

        self.assertEqual(

            list(results.keys()),

            list(EXPECTED_AGENTS)

        )

        for report in results.values():

            self.assertEqual(
                report,
                self.report
            )


    @patch(
        "services.agent_runner.run_agent"
    )
    def test_03_identity_and_responsibilities(
        self,
        mock_agent
    ):

        mock_agent.return_value = self.report

        run_all_agents(

            self.decision,

            self.context

        )

        for (name, responsibilities), call in zip(

            AGENT_ROLES.items(),

            mock_agent.call_args_list

        ):

            role = call.args[0]

            self.assertIn(
                name,
                role
            )

            self.assertIn(
                responsibilities,
                role
            )


    @patch(
        "services.agent_runner.run_agent"
    )
    def test_04_decision_and_context_forwarded(
        self,
        mock_agent
    ):

        mock_agent.return_value = self.report

        run_all_agents(

            self.decision,

            self.context

        )

        for call in mock_agent.call_args_list:

            self.assertEqual(

                call.args[1],

                self.decision

            )

            self.assertEqual(

                call.args[2],

                self.context

            )


    def test_05_complete_board_validation(self):

        reports = {

            name: self.report

            for name in EXPECTED_AGENTS

        }

        self.assertTrue(

            validate_board_reports(reports)

        )


    def test_06_missing_agent_rejected(self):

        reports = {

            name: self.report

            for name in EXPECTED_AGENTS

        }

        del reports["CFO Agent"]

        with self.assertRaises(RuntimeError):

            validate_board_reports(reports)


    def test_07_unexpected_agent_rejected(self):

        reports = {

            name: self.report

            for name in EXPECTED_AGENTS

        }

        reports["Unknown Agent"] = self.report

        with self.assertRaises(RuntimeError):

            validate_board_reports(reports)


    @patch(
        "services.agent_runner.run_agent"
    )
    def test_08_invalid_report_rejected(
        self,
        mock_agent
    ):

        for invalid_report in (
            None,
            "",
            "   ",
            123
        ):

            with self.subTest(
                report=invalid_report
            ):

                mock_agent.reset_mock()

                mock_agent.return_value = (
                    invalid_report
                )

                with self.assertRaises(
                    RuntimeError
                ):

                    run_all_agents(
                        self.decision,
                        self.context
                    )

                mock_agent.assert_called_once()


    @patch(
        "services.agent_runner.run_agent"
    )
    def test_09_provider_failure_propagated(
        self,
        mock_agent
    ):

        mock_agent.side_effect = [

            self.report,

            RuntimeError(
                "All AI providers unavailable"
            )

        ]

        with self.assertRaises(RuntimeError):

            run_all_agents(

                self.decision,

                self.context

            )

        self.assertEqual(

            mock_agent.call_count,

            2

        )


    @patch(
        "services.agent_runner.run_agent"
    )
    def test_10_missing_stance_report_preserved(
        self,
        mock_agent
    ):

        report_without_stance = (

            "## Recommendation\n\n"

            "More information is required."

        )

        mock_agent.return_value = (
            report_without_stance
        )

        results = run_all_agents(

            self.decision,

            self.context

        )

        self.assertEqual(

            len(results),

            8

        )

        self.assertTrue(

            validate_board_reports(results)

        )

        for report in results.values():

            self.assertEqual(

                report,

                report_without_stance

            )


if __name__ == "__main__":

    unittest.main(verbosity=2)
