from flask import jsonify
from werkzeug.exceptions import HTTPException

try:
    from marshmallow import ValidationError
except ImportError:
    # marshmallow is not currently a project dependency; the handler is
    # registered defensively in case it's introduced later.
    ValidationError = None


def register_error_handlers(app):
    """
    Registers global JSON error handlers so no unhandled exception ever
    returns an HTML page or leaks stack traces / filesystem paths.

    Note: IntegrityError is intentionally NOT handled globally. Each
    service function that performs a commit() (check_in, create_user,
    create_member) already wraps it in its own try/except IntegrityError
    to return a specific, context-aware message and status code (e.g.
    "Member has already checked in today.", "Username already exists.").
    A global handler here would either never fire (because service-level
    handling already caught it) or, if it did fire, would return a
    generic message that is less useful than the service-level one.
    """

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        return jsonify({
            "success": False,
            "message": error.description or "Request failed.",
        }), error.code
        
    if ValidationError is not None:
        @app.errorhandler(ValidationError)
        def handle_validation_error(error):
            return jsonify({
                "success": False,
                "message": "Validation failed.",
                "errors": getattr(error, "messages", str(error)),
            }), 422

    @app.errorhandler(Exception)
    def handle_generic_exception(error):
        return jsonify({
            "success": False,
            "message": "Internal server error.",
        }), 500