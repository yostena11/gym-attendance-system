from flask_jwt_extended import jwt_required

from app.blueprints.users import users_bp
from app.blueprints.users.services import (
    create_user,
    list_users,
    get_user,
    update_user,
    update_status,
    reset_password,
)
from app.models.enums import UserRole
from app.security.decorators import roles_required


@users_bp.route("/", methods=["POST"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
)
def register_user():
    return create_user()

@users_bp.route("/", methods=["GET"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
)
def get_users():
    return list_users()

@users_bp.route("/<int:user_id>", methods=["GET"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
)
def get_user_details(user_id):
    return get_user(user_id)

@users_bp.route("/<int:user_id>", methods=["PUT"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
)
def edit_user(user_id):
    return update_user(user_id)

@users_bp.route("/<int:user_id>/status", methods=["PATCH"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
)
def update_user_status(user_id):
    return update_status(user_id)

@users_bp.route("/<int:user_id>/password", methods=["PATCH"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
)
def reset_user_password(user_id):
    return reset_password(user_id)
