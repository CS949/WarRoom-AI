from flask import (
    Blueprint,
    jsonify,
    session,
    current_app
)

from services.database import decisions_collection

from services.consensus import SCORING_METHOD


history_bp = Blueprint(
    "history",
    __name__
)


MAX_HISTORY_RECORDS = 50

LEGACY_SCORING_METHOD = "legacy_unversioned"


def format_history_record(item):

    """
    Prepare history records while keeping
    old and new scoring methods separate.
    """

    scoring_method = (
        item.get("scoring_method")
        or LEGACY_SCORING_METHOD
    )

    consensus_score = item.get("consensus_score")

    conflict_score = item.get("conflict_score")

    # Validate current scoring information
    scoring_available = (

        scoring_method == SCORING_METHOD

        and item.get("scoring_available") is True

        and type(consensus_score) is int

        and type(conflict_score) is int

        and 0 <= consensus_score <= 100

        and 0 <= conflict_score <= 100

        and consensus_score + conflict_score == 100

    )

    # Do not display invalid current scores
    if (
        scoring_method == SCORING_METHOD
        and not scoring_available
    ):

        consensus_score = None

        conflict_score = None

    return {

        "decision": item.get(
            "decision",
            "No Decision"
        ),

        "consensus_score": consensus_score,

        "conflict_score": conflict_score,

        "scoring_method": scoring_method,

        "scoring_available": scoring_available,

        "stance_summary": item.get("stance_summary"),

        "agent_count": item.get("agent_count")

    }


@history_bp.route("/api/history", methods=["GET"])
def history():

    try:

        # Retrieve signed session identity
        session_id = session.get("session_id")

        # New visitors have empty history
        if (
            not isinstance(session_id, str)
            or not session_id
        ):

            response = jsonify([])

            response.headers["Cache-Control"] = (
                "no-store"
            )

            return response

        # Retrieve only records owned by this visitor
        data = decisions_collection.find(

            {
                "session_id": session_id
            },

            {
                "_id": 0,

                "decision": 1,

                "consensus_score": 1,

                "conflict_score": 1,

                "scoring_method": 1,

                "scoring_available": 1,

                "stance_summary": 1,

                "agent_count": 1

            }

        ).sort(

            "_id", -1

        ).limit(

            MAX_HISTORY_RECORDS

        )

        # Prepare private history records
        records = [

            format_history_record(item)

            for item in data

        ]

        response = jsonify(records)

        response.headers["Cache-Control"] = (
            "no-store"
        )

        return response

    except Exception as error:

        current_app.logger.error(

            "History retrieval failed: %s",

            type(error).__name__

        )

        response = jsonify({

            "success": False,

            "error": (
                "Unable to retrieve decision history. "
                "Please try again later."
            )

        })

        response.headers["Cache-Control"] = (
            "no-store"
        )

        return response, 500
