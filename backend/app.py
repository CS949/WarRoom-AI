import os

from pathlib import Path

from flask import (
    Flask,
    jsonify,
    send_from_directory,
    request,
    abort
)

from dotenv import load_dotenv


# Application paths

BACKEND_DIR = Path(__file__).resolve().parent

PROJECT_ROOT = BACKEND_DIR.parent

FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"


# Load local environment configuration

load_dotenv(BACKEND_DIR / ".env")


# Import API blueprints

from routes.analyze import analyze_bp
from routes.history import history_bp


# Application environment

APP_ENV = os.getenv(
    "WARROOM_ENV",
    "production"
).strip().lower()

if APP_ENV not in ("local", "production"):

    raise RuntimeError(
        "Invalid WARROOM_ENV configuration"
    )


# Flask session secret

SECRET_KEY = os.getenv(
    "FLASK_SECRET_KEY",
    ""
).strip()

if len(SECRET_KEY) < 32:

    raise RuntimeError(
        "FLASK_SECRET_KEY must contain "
        "at least 32 characters"
    )


# Initialize Flask

app = Flask(
    __name__,
    static_folder=None
)


# Application configuration

app.config.update(

    SECRET_KEY=SECRET_KEY,

    SESSION_COOKIE_NAME="warroom_session",

    SESSION_COOKIE_HTTPONLY=True,

    SESSION_COOKIE_SECURE=(
        APP_ENV == "production"
    ),

    SESSION_COOKIE_SAMESITE="Lax",

    DEBUG=False

)


# Register REST API blueprints

app.register_blueprint(analyze_bp)

app.register_blueprint(history_bp)


# Basic security response headers

@app.after_request
def add_security_headers(response):

    response.headers.setdefault(
        "X-Content-Type-Options",
        "nosniff"
    )

    response.headers.setdefault(
        "X-Frame-Options",
        "DENY"
    )

    response.headers.setdefault(
        "Referrer-Policy",
        "strict-origin-when-cross-origin"
    )

    # Prevent caching of API responses

    if (
        request.path == "/api"
        or request.path.startswith("/api/")
    ):

        response.headers["Cache-Control"] = (
            "no-store"
        )

    return response


# Lightweight application health check

@app.route("/health", methods=["GET"])
def health():

    response = jsonify({

        "status": "healthy",

        "service": "WarRoom AI"

    })

    response.headers["Cache-Control"] = (
        "no-store"
    )

    return response


# Serve the compiled Vue application

@app.route("/", methods=["GET"])
@app.route("/history", methods=["GET"])
@app.route("/about", methods=["GET"])
def serve_frontend():

    index_file = FRONTEND_DIST / "index.html"

    if not index_file.is_file():

        # Preserve backend-only local development

        if APP_ENV == "local":

            return jsonify({

                "message": "WarRoom AI Backend Running",

                "frontend": "Not built"

            })

        # Production requires a compiled frontend

        return jsonify({

            "success": False,

            "error": "Frontend build unavailable."

        }), 503

    response = send_from_directory(

        FRONTEND_DIST,

        "index.html"

    )

    # Avoid serving outdated frontend entry points

    response.headers["Cache-Control"] = (
        "no-cache"
    )

    return response


# Serve compiled JavaScript and CSS assets

@app.route("/assets/<path:filename>", methods=["GET"])
def serve_assets(filename):

    return send_from_directory(

        FRONTEND_DIST / "assets",

        filename

    )


# Serve public frontend files such as
# favicon.ico, vite.svg and robots.txt

@app.route("/<filename>", methods=["GET"])
def serve_public_file(filename):

    if filename.startswith("."):

        abort(404)

    if filename == "api":

        abort(404)

    return send_from_directory(

        FRONTEND_DIST,

        filename

    )


# Return JSON for invalid API routes

@app.errorhandler(404)
def handle_not_found(error):

    if (
        request.path == "/api"
        or request.path.startswith("/api/")
    ):

        return jsonify({

            "success": False,

            "error": "API endpoint not found."

        }), 404

    return error


# Return JSON for unsupported API methods

@app.errorhandler(405)
def handle_method_not_allowed(error):

    if (
        request.path == "/api"
        or request.path.startswith("/api/")
    ):

        response = jsonify({

            "success": False,

            "error": "HTTP method not allowed."

        })

        response.status_code = 405

        allow_header = error.get_response().headers.get(
            "Allow"
        )

        if allow_header:

            response.headers["Allow"] = allow_header

        return response

    return error


# Local development entry point
# Production will use Gunicorn instead.

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=False

    )
