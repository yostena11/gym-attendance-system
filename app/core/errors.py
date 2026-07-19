from flask import jsonify
from werkzeug.exceptions import HTTPException

try:
    from marshmallow import ValidationError
except ImportError:
    ValidationError = None


def register_error_handlers(app):

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        return jsonify({
            "success": False,
            "message": error.description or "Request failed."
        }), error.code

    if ValidationError is not None:

        @app.errorhandler(ValidationError)
        def handle_validation_error(error):
            return jsonify({
                "success": False,
                "message": "Validation failed.",
                "errors": getattr(error, "messages", str(error))
            }), 422

    @app.errorhandler(Exception)
    def handle_generic_exception(error):
        return jsonify({
            "success": False,
            "message": "Internal server error."
        }), 500