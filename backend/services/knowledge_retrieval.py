import re
import sqlite3

from contextlib import closing

from services.knowledge_base import (
    KNOWLEDGE_BASE,
    TOPIC_ALIASES,
    GENERAL_CONTEXT
)


STOP_WORDS = {

    "a", "an", "the", "is", "are",

    "in", "on", "of", "to", "for",

    "and", "or", "we", "our", "should",

    "can", "could", "would", "be",

    "into", "with", "how", "what"

}


def get_knowledge_context(decision, limit=5):
    """
    Retrieve relevant local knowledge using
    SQLite FTS5 and BM25 ranking.

    Returns topic-specific notes followed by
    general strategic evaluation guidelines.
    """

    # Extract searchable words

    words = re.findall(

        r"[a-zA-Z0-9]+",

        decision.lower()

    )

    # Remove stop words and duplicate keywords

    keywords = list(dict.fromkeys(

        word

        for word in words

        if word not in STOP_WORDS

    ))[:30]

    context = []

    if keywords:

        # Create a temporary in-memory SQLite database

        with closing(

            sqlite3.connect(":memory:")

        ) as connection:

            # Create full-text search index

            connection.execute("""

                CREATE VIRTUAL TABLE knowledge

                USING fts5(topic, aliases, content)

            """)

            # Index local knowledge topics

            for topic, notes in KNOWLEDGE_BASE.items():

                connection.execute(

                    """

                    INSERT INTO knowledge

                    (topic, aliases, content)

                    VALUES (?, ?, ?)

                    """,

                    (

                        topic,

                        TOPIC_ALIASES.get(topic, ""),

                        "\n".join(notes)

                    )

                )

            # Construct full-text search query

            query = " OR ".join(

                f'"{word}"'

                for word in keywords

            )

            # Retrieve relevant knowledge using BM25

            results = connection.execute(

                """

                SELECT topic, content

                FROM knowledge

                WHERE knowledge MATCH ?

                ORDER BY bm25(knowledge)

                LIMIT ?

                """,

                (query, limit)

            ).fetchall()

            # Format retrieved knowledge

            for topic, content in results:

                context.append(

                    f"[Internal knowledge: {topic}]\n"

                    f"{content}"

                )

    # Handle decisions without matching knowledge

    if not context:

        context.append(

            "No matching topic-specific notes found."

        )

    # Include general evaluation guidelines

    context.append(

        "General evaluation guidelines:\n"

        + "\n".join(GENERAL_CONTEXT)

    )

    return "\n\n".join(context)
