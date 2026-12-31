import unittest

from services.knowledge_base import (
    KNOWLEDGE_BASE,
    TOPIC_ALIASES,
    GENERAL_CONTEXT
)

from services.knowledge_retrieval import (
    get_knowledge_context
)


class TestKnowledgeRetrieval(unittest.TestCase):

    def test_01_knowledge_base_integrity(self):

        self.assertEqual(
            len(KNOWLEDGE_BASE),
            7
        )

        total_notes = sum(

            len(notes)

            for notes in KNOWLEDGE_BASE.values()

        )

        self.assertEqual(total_notes, 21)

        self.assertEqual(
            len(GENERAL_CONTEXT),
            6
        )

        self.assertEqual(

            set(KNOWLEDGE_BASE),

            set(TOPIC_ALIASES)

        )


    def test_02_ev_topic_retrieval(self):

        context = get_knowledge_context(
            "Should we launch EV charging stations?"
        )

        self.assertIn(
            "[Internal knowledge: ev]",
            context
        )

        self.assertIn(
            "Electric Vehicle Infrastructure",
            context
        )


    def test_03_topic_alias_retrieval(self):

        context = get_knowledge_context(
            "Electric vehicles"
        )

        self.assertIn(
            "[Internal knowledge: ev]",
            context
        )


    def test_04_multiple_topic_retrieval(self):

        context = get_knowledge_context(
            "Launch EV charging stations in India"
        )

        self.assertIn(
            "[Internal knowledge: ev]",
            context
        )

        self.assertIn(
            "[Internal knowledge: india]",
            context
        )


    def test_05_healthcare_alias_retrieval(self):

        context = get_knowledge_context(
            "Hospital"
        )

        self.assertIn(
            "[Internal knowledge: healthcare]",
            context
        )

        self.assertIn(
            "Patient safety",
            context
        )


    def test_06_general_context_always_included(self):

        context = get_knowledge_context(
            "AI startup"
        )

        self.assertIn(
            "General evaluation guidelines:",
            context
        )

        for guideline in GENERAL_CONTEXT:

            self.assertIn(
                guideline,
                context
            )


    def test_07_unmatched_topic_handling(self):

        context = get_knowledge_context(
            "xyzabc123"
        )

        self.assertIn(
            "No matching topic-specific notes found.",
            context
        )

        self.assertIn(
            "General evaluation guidelines:",
            context
        )


    def test_08_empty_decision_handling(self):

        context = get_knowledge_context("")

        self.assertIn(
            "No matching topic-specific notes found.",
            context
        )

        self.assertIn(
            "General evaluation guidelines:",
            context
        )


    def test_09_retrieval_limit(self):

        context = get_knowledge_context(

            "EV India Japan startup healthcare education AI",

            limit=2

        )

        self.assertEqual(

            context.count("[Internal knowledge:"),

            2

        )


    def test_10_special_character_handling(self):

        context = get_knowledge_context(

            'EV "India" (*): + ?'

        )

        self.assertIn(
            "[Internal knowledge: ev]",
            context
        )

        self.assertIn(
            "[Internal knowledge: india]",
            context
        )

        self.assertIn(
            "General evaluation guidelines:",
            context
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
