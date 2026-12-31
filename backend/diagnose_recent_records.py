from services.database import decisions_collection

from verify_live_analysis import TEST_DECISION

from services.consensus import extract_stance


def diagnose_recent_records():

    print("=" * 60)
    print("WARROOM-AI - RECENT RECORD DIAGNOSTICS")
    print("=" * 60)

    records = list(
        decisions_collection.find(
            {},
            {
                "_id": 1,
                "decision": 1,
                "agents": 1,
                "scoring_method": 1,
                "stance_summary": 1,
                "agent_count": 1,
                "scoring_available": 1,
                "consensus_score": 1,
                "conflict_score": 1
            }
        ).sort("_id", -1).limit(5)
    )

    print(
        "Total database records:",
        decisions_collection.count_documents({})
    )

    for index, record in enumerate(records, start=1):

        print("\n" + "-" * 60)
        print(f"RECENT RECORD {index}")
        print("-" * 60)

        record_id = record.get("_id")

        if hasattr(record_id, "generation_time"):

            print(
                "Created at (UTC):",
                record_id.generation_time.isoformat()
            )

        decision = record.get("decision", "")

        print(
            "Exact test decision match:",
            decision == TEST_DECISION
        )

        print(
            "Decision text length:",
            len(decision) if isinstance(decision, str) else "N/A"
        )

        agents = record.get("agents", {})

        if not isinstance(agents, dict):
            agents = {}

        valid_stances = sum(
            extract_stance(report) is not None
            for report in agents.values()
        )

        print("Actual agent reports:", len(agents))

        print(
            "Stored agent count:",
            record.get("agent_count", "MISSING")
        )

        print(
            "Scoring method:",
            record.get("scoring_method", "MISSING")
        )

        print("Recognized stances:", valid_stances)

        print(
            "Stance summary:",
            record.get("stance_summary", "MISSING")
        )

        print(
            "Scoring available:",
            record.get("scoring_available", "MISSING")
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
        print("No records found.")

    print("\n" + "=" * 60)
    print("AI requests made: 0")
    print("Daily analysis slots consumed: 0")
    print("Database writes made: 0")
    print("=" * 60)


if __name__ == "__main__":

    diagnose_recent_records()
