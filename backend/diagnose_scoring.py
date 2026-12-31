import inspect
import importlib

from services.database import decisions_collection
from services.consensus import SCORING_METHOD
from services.agents import run_agent
from services.agent_runner import EXPECTED_AGENTS

from verify_live_analysis import TEST_DECISION


def diagnose():

    print("=" * 60)
    print("WARROOM-AI - SCORING DIAGNOSTICS")
    print("=" * 60)

    # Inspect the current backend source files

    analyze_module = importlib.import_module(
        "routes.analyze"
    )

    analyze_source = inspect.getsource(
        analyze_module.analyze
    )

    agent_source = inspect.getsource(
        run_agent
    )

    print("\nBACKEND SOURCE VERIFICATION")
    print("-" * 60)

    print(
        "Analyze module location:",
        analyze_module.__file__
    )

    print(
        "Scoring method:",
        SCORING_METHOD
    )

    print(
        "Expected executive agents:",
        len(EXPECTED_AGENTS)
    )

    required_fields = [
        "scoring_method",
        "stance_summary",
        "agent_stances",
        "agent_count",
        "scoring_available"
    ]

    for field in required_fields:

        print(
            f"Analyze API contains {field}:",
            field in analyze_source
        )

    print(
        "Agent prompt contains stance instructions:",
        "Stance classification" in agent_source
    )

    print(
        "Agent prompt contains explicit stance format:",
        "Stance: CONDITIONAL" in agent_source
    )

    # Inspect matching MongoDB records

    print("\nMONGODB RECORD VERIFICATION")
    print("-" * 60)

    total_records = (
        decisions_collection.count_documents({
            "decision": TEST_DECISION
        })
    )

    print(
        "Total matching records:",
        total_records
    )

    records = list(

        decisions_collection.find(
            {"decision": TEST_DECISION},
            {
                "_id": 1,
                "scoring_method": 1,
                "agent_count": 1,
                "consensus_score": 1,
                "conflict_score": 1,
                "scoring_available": 1,
                "stance_summary": 1,
                "agent_stances": 1
            }
        ).sort("_id", -1).limit(5)

    )

    for index, record in enumerate(
        records,
        start=1
    ):

        print("\n" + "-" * 60)
        print(f"MATCHING RECORD {index}")

        record_id = record.get("_id")

        if hasattr(record_id, "generation_time"):

            print(
                "ObjectId timestamp (UTC):",
                record_id.generation_time.isoformat()
            )

        for field in required_fields:

            print(
                f"{field}:",
                record.get(field, "MISSING")
            )

        print(
            "Consensus score:",
            record.get("consensus_score")
        )

        print(
            "Conflict score:",
            record.get("conflict_score")
        )

    if not records:

        print("No matching analysis records found.")

    print("\n" + "=" * 60)
    print("Additional AI requests: 0")
    print("Additional daily slots consumed: 0")
    print("Database writes: 0")
    print("=" * 60)


if __name__ == "__main__":

    diagnose()
