from flask import jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.blueprints.attendance import attendance_bp
from app.blueprints.attendance.services import (
    record_attendance,
    find_member_by_qr,
    find_member_by_employee_id,
    list_attendance,
    AttendanceError,
)
from app.models.enums import AttendanceMethod, UserRole
from app.security.decorators import roles_required


@attendance_bp.route("/check-in", methods=["POST"])
@jwt_required()
def attendance_check_in():
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body is required."
        }), 400

    qr_token = data.get("qr_token")

    if not qr_token:
        return jsonify({
            "success": False,
            "message": "QR token is required."
        }), 400

    user_id = int(get_jwt_identity())

    member = find_member_by_qr(qr_token)

    if not member:
        return jsonify({
            "success": False,
            "message": "Invalid QR code."
        }), 404

    try:
        attendance = record_attendance(
            member=member,
            user_id=user_id,
            attendance_method=AttendanceMethod.QR,
        )
    except AttendanceError as error:
        return jsonify({
            "success": False,
            "message": error.message,
        }), error.status_code

    return jsonify({
        "success": True,
        "message": "Attendance recorded successfully.",
        "data": {
            "attendance_id": attendance.id,
            "member_id": member.id,
            "member_code": member.member_code,
            "employee_id": member.employee_id,
            "full_name": member.full_name,
            "branch_id": member.branch_id,
            "attendance_method": attendance.attendance_method.value,
            "check_in_time": f"{attendance.check_in_time.isoformat()}Z",
        }
    }), 201


@attendance_bp.route("/", methods=["GET"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
    UserRole.RECEPTIONIST.value,
)
def get_attendance():
    result = list_attendance()
    return jsonify({
        "success": True,
        "count": len(result),
        "data": result,
    }), 200

@attendance_bp.route("/check-in/employee-id", methods=["POST"])
@jwt_required()
def attendance_check_in_employee_id():
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body is required."
        }), 400

    employee_id = data.get("employee_id")

    if not employee_id:
        return jsonify({
            "success": False,
            "message": "Employee ID is required."
        }), 400

    user_id = int(get_jwt_identity())

    member = find_member_by_employee_id(employee_id)

    if not member:
        return jsonify({
            "success": False,
            "message": "Member with the provided Employee ID not found."
        }), 404

    try:
        attendance = record_attendance(
            member=member,
            user_id=user_id,
            attendance_method=AttendanceMethod.EMPLOYEE_ID,
        )
    except AttendanceError as error:
        return jsonify({
            "success": False,
            "message": error.message,
        }), error.status_code

    return jsonify({
        "success": True,
        "message": "Attendance recorded successfully.",
        "data": {
            "attendance_id": attendance.id,
            "member_id": member.id,
            "member_code": member.member_code,
            "employee_id": member.employee_id,
            "full_name": member.full_name,
            "branch_id": member.branch_id,
            "attendance_method": attendance.attendance_method.value,
            "check_in_time": f"{attendance.check_in_time.isoformat()}Z",
        }
    }), 201