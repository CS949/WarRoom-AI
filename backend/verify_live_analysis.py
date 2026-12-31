from services.database import decisions_collection

from services.agent_runner import (
    EXPECTED_AGENTS,
    validate_board_reports
)

from services.consensus import (
    SCORING_METHOD,
    calculate_scores,
    get_stance_summary,
    extract_stance
)


TEST_DECISION = (
    "Should we launch solar-powered EV charging "
    "stations in rural India with an initial "
    "budget of ₹25 lakh, starting with a six-month "
    "pilot across three villages? Consider financial "
    "feasibility, customer demand, infrastructure, "
    "legal compliance, operational risks, ethical "
    "accessibility and environmental sustainability."
)


def verify_live_analysis():

    print("=" * 60)
    print("WARROOM-AI V2.0 - LIVE ANALYSIS VERIFICATION")
    print("=" * 60)

    # Retrieve the latest matching analysis

    record = decisions_collection.find_one(

        {"decision": TEST_DECISION},

        sort=[("_id", -1)]

    )

    if record is None:

        print("Matching analysis not found.")

        print(
            "Complete the test decision on the "
            "website before running this script."
        )

        return False

    results = []

    def check(name, condition):

        passed = bool(condition)

        results.append(passed)

        status = "PASS" if passed else "FAIL"

        print(f"{name}: {status}")

    agents = record.get("agents", {})

    moderator = record.get("moderator", "")

    stance_summary = record.get("stance_summary")

    agent_stances = record.get("agent_stances")

    consensus_score = record.get("consensus_score")

    conflict_score = record.get("conflict_score")

    scoring_available = record.get(
        "scoring_available"
    )

    # Validate all eight executive reports

    try:

        complete_board = validate_board_reports(
            agents
        )

    except RuntimeError:

        complete_board = False

    # Recalculate all scoring information

    expected_summary = get_stance_summary(
        agents
    )

    expected_consensus, expected_conflict = (
        calculate_scores(agents)
    )

    expected_stances = {

        name: extract_stance(report) or "UNKNOWN"

        for name, report in agents.items()

    } if isinstance(agents, dict) else {}

    expected_available = (

        expected_consensus is not None

        and expected_conflict is not None

    )

    # Verify saved analysis

    check(

        "Decision saved in MongoDB",

        record.get("decision") == TEST_DECISION

    )

    check(

        "All eight expected agents present",

        complete_board

    )

    check(

        "Agent count correctly saved",

        record.get("agent_count") == 8

    )

    check(

        "Moderator recommendation saved",

        isinstance(moderator, str)

        and bool(moderator.strip())

    )

    check(

        "Knowledge retrieval field saved",

        isinstance(
            record.get("foundry_context"),
            str
        )

    )

    check(

        "Correct scoring methodology",

        record.get("scoring_method")
        == SCORING_METHOD

    )

    check(

        "Executive stance summary matches",

        stance_summary == expected_summary

    )

    check(

        "Individual agent stances match",

        agent_stances == expected_stances

    )

    check(

        "Consensus calculation matches",

        "consensus_score" in record

        and consensus_score
        == expected_consensus

    )

    check(

        "Disagreement calculation matches",

        "conflict_score" in record

        and conflict_score
        == expected_conflict

    )

    check(

        "Scoring availability correctly saved",

        scoring_available
        is expected_available

    )

    check(

        "Agreement and disagreement consistency",

        (

            type(consensus_score) is int

            and type(conflict_score) is int

            and 0 <= consensus_score <= 100

            and 0 <= conflict_score <= 100

            and consensus_score + conflict_score
            == 100

        )

        if expected_available

        else (

            consensus_score is None

            and conflict_score is None

        )

    )

    check(

        "Private session ownership saved",

        isinstance(
            record.get("session_id"),
            str
        )

        and bool(record.get("session_id"))

    )

    print("-" * 60)

    print("INDIVIDUAL EXECUTIVE POSITIONS")

    print("-" * 60)

    for name in EXPECTED_AGENTS:

        print(

            f"{name}: "

            f"{expected_stances.get(name, 'UNKNOWN')}"

        )

    print("-" * 60)

    print("EXECUTIVE VOTING SUMMARY")

    print("-" * 60)

    for stance, count in expected_summary.items():

        print(f"{stance}: {count}")

    print("-" * 60)

    print(

        "Stance Agreement:",

        f"{consensus_score}%"

        if consensus_score is not None

        else "N/A"

    )

    print(

        "Stance Disagreement:",

        f"{conflict_score}%"

        if conflict_score is not None

        else "N/A"

    )

    print(

        "Scoring Method:",

        record.get("scoring_method")

    )

    print(

        "Valid Stances:",

        8 - expected_summary["UNKNOWN"],

        "/ 8"

    )

    print("-" * 60)

    print("Additional AI requests made: 0")

    print("Additional daily slots consumed: 0")

    print("Database writes made: 0")

    print(

        f"Passed: {sum(results)}/{len(results)}"

    )

    print("=" * 60)

    return all(results)


if __name__ == "__main__":

    success = verify_live_analysis()

    raise SystemExit(
        0 if success else 1
    )
