from flask_jwt_extended import jwt_required

from app.blueprints.members import members_bp
from app.blueprints.members.services import (
    create_member,
    list_members,
    get_member,
    update_member,
    update_member_status,
    search_members,
    renew_membership,
    list_membership_renewals,
)
from app.models.enums import UserRole
from app.security.decorators import roles_required


@members_bp.route("/", methods=["POST"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.RECEPTIONIST.value,
)
def register_member():
    return create_member()

# List Members
@members_bp.route("/", methods=["GET"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
    UserRole.RECEPTIONIST.value,
)
def get_members():
    return list_members()

@members_bp.route("/search", methods=["GET"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
    UserRole.RECEPTIONIST.value,
)
def search():
    return search_members()

# Get Member Details
@members_bp.route("/<int:member_id>", methods=["GET"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
    UserRole.RECEPTIONIST.value,
)
def get_member_details(member_id):
    return get_member(member_id)


# Update Member
@members_bp.route("/<int:member_id>", methods=["PATCH"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
    UserRole.RECEPTIONIST.value,
)
def update_member_info(member_id):
    return update_member(member_id)

@members_bp.route("/<int:member_id>/renew", methods=["POST"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
    UserRole.RECEPTIONIST.value,
)
def renew(member_id):
    return renew_membership(member_id)


@members_bp.route("/<int:member_id>/renewals", methods=["GET"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
    UserRole.RECEPTIONIST.value,
)
def get_member_renewals(member_id):
    return list_membership_renewals(member_id)
