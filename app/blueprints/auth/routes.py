from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required

from app.blueprints.auth import auth_bp
from app.blueprints.auth.services import login as login_service
from app.models.enums import UserRole
from app.security.decorators import roles_required

@auth_bp.route("/login", methods=["POST"])
def login():
    return login_service()

@auth_bp.route("/me", methods=["GET"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
    UserRole.RECEPTIONIST.value,
)
def me():
    identity = get_jwt_identity()
    claims = get_jwt()

    return {
        "success": True,
        "data": {
            "user_id": identity,
            "username": claims["username"],
            "role": claims["role"],
            "branch_id": claims["branch_id"],
        },
    }, 200

@auth_bp.route("/logout", methods=["POST"])
def logout():
    return {
        "success": True,
        "message": "Logged out successfully."
    }, 200
    
