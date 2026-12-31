import json

from uuid import uuid4

from flask import (
    Blueprint,
    request,
    jsonify,
    current_app,
    session
)

from services.agent_runner import (
    run_all_agents,
    validate_board_reports
)

from services.moderator import generate_moderator_report

from services.consensus import (
    calculate_scores,
    get_stance_summary,
    extract_stance,
    SCORING_METHOD
)

from services.database import decisions_collection
from services.knowledge_retrieval import get_knowledge_context
from services.rate_limiter import reserve_analysis
from services.turnstile import verify_turnstile


analyze_bp = Blueprint("analyze", __name__)

MAX_DECISION_LENGTH = 2000


@analyze_bp.route("/api/analyze", methods=["POST"])
def analyze():

    try:

        data = request.get_json(silent=True)

        # Support JSON strings from existing clients
        if isinstance(data, str):

            try:
                data = json.loads(data)

            except json.JSONDecodeError:
                data = None

        # Validate request structure
        if not isinstance(data, dict):

            return jsonify({
                "success": False,
                "error": "Invalid JSON request."
            }), 400

        decision = data.get("decision", "")

        # Validate decision type
        if not isinstance(decision, str):

            return jsonify({
                "success": False,
                "error": "Decision must be text."
            }), 400

        decision = decision.strip()

        # Reject empty decisions
        if not decision:

            return jsonify({
                "success": False,
                "error": "Decision is required."
            }), 400

        # Reject oversized decisions
        if len(decision) > MAX_DECISION_LENGTH:

            return jsonify({
                "success": False,
                "error": (
                    f"Decision must not exceed "
                    f"{MAX_DECISION_LENGTH} characters."
                )
            }), 400

        # Cloudflare Turnstile verification
        turnstile_token = data.get(
            "turnstile_token", ""
        )

        if not verify_turnstile(turnstile_token):

            return jsonify({
                "success": False,
                "error": (
                    "Security verification failed. "
                    "Please complete the verification again."
                )
            }), 403

        # Reserve daily analysis allowance
        if not reserve_analysis():

            return jsonify({
                "success": False,
                "error": (
                    "Daily demo limit reached. "
                    "Please try again after 5:30 AM IST."
                )
            }), 429

        # Retrieve local knowledge context
        foundry_context = get_knowledge_context(
            decision
        )

        # Execute all eight executive agents
        agents = run_all_agents(
            decision,
            foundry_context
        )

        # Validate complete executive board
        validate_board_reports(agents)

        # Extract individual executive stances
        agent_stances = {

            name: extract_stance(report) or "UNKNOWN"

            for name, report in agents.items()

        }

        # Generate executive voting summary
        stance_summary = get_stance_summary(
            agents
        )

        # Calculate pairwise stance agreement
        consensus_score, conflict_score = (
            calculate_scores(agents)
        )

        # Determine whether scoring is available
        scoring_available = (
            consensus_score is not None
            and conflict_score is not None
        )

        # Generate final moderator recommendation
        moderator_report = generate_moderator_report(
            decision,
            agents
        )

        # Retrieve or generate signed session identity
        session_id = session.get("session_id")

        if (
            not isinstance(session_id, str)
            or not session_id
        ):

            session_id = uuid4().hex

        # Prepare complete analysis result
        result = {

            "decision": decision,

            "foundry_context": foundry_context,

            "agents": agents,

            "moderator": moderator_report,

            "consensus_score": consensus_score,

            "conflict_score": conflict_score,

            "scoring_method": SCORING_METHOD,

            "stance_summary": stance_summary,

            "agent_stances": agent_stances,

            "agent_count": len(agents),

            "scoring_available": scoring_available

        }

        # Associate database record with its owner
        database_record = {

            **result,

            "session_id": session_id

        }

        # Save private analysis
        decisions_collection.insert_one(
            database_record
        )

        # Maintain visitor session
        session["session_id"] = session_id

        # Return analysis without internal session ID
        response = jsonify({

            "success": True,

            **result

        })

        # Prevent caching of private results
        response.headers["Cache-Control"] = "no-store"

        return response

    except Exception as error:

        current_app.logger.error(

            "Analysis failed: %s",

            type(error).__name__

        )

        return jsonify({

            "success": False,

            "error": (
                "Unable to complete the analysis. "
                "Please try again later."
            )

        }), 500
