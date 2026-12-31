import re

from collections import Counter
from itertools import combinations


SCORING_METHOD = "pairwise_stance_v2"


VALID_STANCES = {

    "PROCEED",

    "CONDITIONAL",

    "DO NOT PROCEED",

    "INSUFFICIENT INFORMATION"

}


def extract_stance(report):

    """
    Extract the explicit stance from an agent's
    Recommendation section.

    Return None when a valid stance is unavailable.
    """

    if not isinstance(report, str):
        return None

    report = report.replace(
        "\r\n", "\n"
    ).replace(
        "\r", "\n"
    )

    # Find the standardized Recommendation heading

    headings = list(
        re.finditer(
            r"(?im)^[ \t]*##[ \t]+Recommendation[ \t]*$",
            report
        )
    )

    # Require exactly one Recommendation section

    if len(headings) != 1:
        return None

    recommendation = report[
        headings[0].end():
    ]

    # Stop at the next Markdown heading

    recommendation = re.split(
        r"(?m)^[ \t]*#{1,6}[ \t]+",
        recommendation,
        maxsplit=1
    )[0]

    # Retrieve the first non-empty line

    lines = [

        line.strip()

        for line in recommendation.splitlines()

        if line.strip()

    ]

    if not lines:
        return None

    # Support plain and common bold Markdown formats

    stance_line = lines[0].replace(
        "**", ""
    ).strip()

    match = re.fullmatch(

        r"Stance:[ \t]*(.+)",

        stance_line,

        flags=re.IGNORECASE

    )

    if not match:
        return None

    stance = match.group(1).strip().upper()

    if stance not in VALID_STANCES:
        return None

    return stance


def get_stance_summary(agents):

    """
    Count the explicit stances of supplied agents.
    """

    summary = {

        "PROCEED": 0,

        "CONDITIONAL": 0,

        "DO NOT PROCEED": 0,

        "INSUFFICIENT INFORMATION": 0,

        "UNKNOWN": 0

    }

    if not isinstance(agents, dict):
        return summary

    for report in agents.values():

        stance = extract_stance(report)

        if stance is None:

            summary["UNKNOWN"] += 1

        else:

            summary[stance] += 1

    return summary


def calculate_scores(agents):

    """
    Calculate deterministic pairwise stance agreement.

    Return:
        (consensus_score, conflict_score)

    Return (None, None) when there is insufficient
    valid stance information.
    """

    if not isinstance(agents, dict):
        return None, None

    if len(agents) < 2:
        return None, None

    stances = [

        extract_stance(report)

        for report in agents.values()

    ]

    # Do not fabricate scores when an agent's
    # explicit stance is missing or invalid.

    if any(stance is None for stance in stances):

        return None, None

    # Compare every unique pair of agents

    pairs = list(
        combinations(stances, 2)
    )

    total_pairs = len(pairs)

    matching_pairs = sum(

        first == second

        for first, second in pairs

    )

    # Round to the nearest whole percentage

    consensus_score = (

        100 * matching_pairs + total_pairs // 2

    ) // total_pairs

    conflict_score = 100 - consensus_score

    return consensus_score, conflict_score
