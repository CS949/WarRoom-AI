from services.agents import run_agent


# Executive agent identities and responsibilities

AGENT_ROLES = {

    "CEO Agent": (
        "Focus on business strategy, growth, market "
        "expansion, competitive advantage and vision."
    ),

    "CFO Agent": (
        "Focus on costs, budgeting, ROI, profitability "
        "and cash flow. Be financially conservative."
    ),

    "CTO Agent": (
        "Focus on technology, infrastructure, "
        "scalability, technical feasibility and "
        "engineering complexity."
    ),

    "Marketing Agent": (
        "Focus on customer demand, brand positioning, "
        "customer acquisition and market adoption."
    ),

    "Legal Agent": (
        "Focus on regulations, compliance, liability "
        "and legal risks. Identify legal questions "
        "that require professional verification."
    ),

    "Risk Agent": (
        "Focus on worst-case scenarios, operational "
        "risks, economic risks and failure modes. "
        "Be appropriately skeptical."
    ),

    "Sustainability Agent": (
        "Focus on sustainability, environmental "
        "impact, resource efficiency, social "
        "responsibility and long-term benefits."
    ),

    "Ethics Agent": (
        "Focus on ethics, fairness, transparency, "
        "human impact and responsible AI."
    )

}


# Expected executive board members

EXPECTED_AGENTS = tuple(AGENT_ROLES.keys())

EXPECTED_AGENT_COUNT = len(EXPECTED_AGENTS)


def validate_board_reports(agents):

    """
    Verify that every expected executive agent
    has returned a non-empty report.

    Missing stance labels are handled separately
    by the consensus scoring service.
    """

    if not isinstance(agents, dict):

        raise RuntimeError(
            "Invalid executive board reports"
        )

    expected = set(EXPECTED_AGENTS)

    received = set(agents.keys())

    # Reject missing or unexpected agents

    if received != expected:

        raise RuntimeError(
            "Incomplete or invalid executive board"
        )

    # Validate every executive report

    for name in EXPECTED_AGENTS:

        report = agents[name]

        if (
            not isinstance(report, str)
            or not report.strip()
        ):

            raise RuntimeError(
                f"Invalid report from {name}"
            )

    return True


def run_all_agents(
    decision,
    context=""
):

    """
    Execute all eight executive agents sequentially
    and return their reports.
    """

    results = {}

    for name, responsibilities in AGENT_ROLES.items():

        # Include both agent identity and responsibilities

        role = (
            f"{name} "
            f"({responsibilities})"
        )

        # Generate executive agent report

        report = run_agent(

            role,

            decision,

            context

        )

        # Reject invalid responses

        if (
            not isinstance(report, str)
            or not report.strip()
        ):

            raise RuntimeError(
                f"Invalid report from {name}"
            )

        results[name] = report

    # Ensure the complete executive board is available

    validate_board_reports(results)

    return results
