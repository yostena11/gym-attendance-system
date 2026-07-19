from flask_jwt_extended import jwt_required, get_jwt_identity

from app.blueprints.attendance import attendance_bp
from app.blueprints.attendance.services import (
    check_in,
    list_attendance,
)
from app.models.enums import UserRole
from app.security.decorators import roles_required


@attendance_bp.route("/check-in", methods=["POST"])
@jwt_required()
def attendance_check_in():
    current_user_id = get_jwt_identity()
    return check_in(current_user_id)


@attendance_bp.route("/", methods=["GET"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
    UserRole.RECEPTIONIST.value,
)
def get_attendance():
    return list_attendance()