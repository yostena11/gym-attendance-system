from datetime import date, datetime

from flask import jsonify, request
from flask_jwt_extended import get_jwt, get_jwt_identity
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.attendance import Attendance
from app.models.attendance_schedule import AttendanceSchedule
from app.models.member import Member
from app.models.enums import AttendanceMethod, MemberStatus, DayOfWeek


class WorkoutScheduleError(Exception):
    """
    Raised when a member has no active workout schedule entry for
    today's day of week. Session (morning/evening) is not considered.
    """

    def __init__(self, message):
        super().__init__(message)
        self.message = message


def validate_workout_schedule(member):
    """
    Ensures the member has an active workout schedule entry for today's
    day of week. Morning/Evening are treated as interchangeable in this
    phase — only day_of_week is checked.
    """
    today_day = DayOfWeek(date.today().strftime("%A").lower())

    scheduled_today = member.workout_schedules.filter_by(
        day_of_week=today_day,
        is_active=True,
    ).first()

    if not scheduled_today:
        raise WorkoutScheduleError("Member is not scheduled to work out today.")


def check_in(user_id):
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

    member = Member.query.filter_by(qr_token=qr_token).first()

    if not member:
        return jsonify({
            "success": False,
            "message": "Invalid QR code."
        }), 404

    today = date.today()

    # Check membership expiration
    if member.membership_end < today:
        return jsonify({
            "success": False,
            "message": "Membership has expired."
        }), 403

    # Check member status
    if member.status != MemberStatus.ACTIVE:
        return jsonify({
            "success": False,
            "message": f"Member is {member.status.value}."
        }), 403

    # Check receptionist branch
    claims = get_jwt()
    user_branch_id = claims.get("branch_id")

    if user_branch_id != member.branch_id:
        return jsonify({
            "success": False,
            "message": "Member belongs to another branch."
        }), 403

    # Duplicate Attendance Check
    attendance = Attendance.query.filter_by(
        member_id=member.id,
        attendance_date=today,
    ).first()

    if attendance:
        return jsonify({
            "success": False,
            "message": "Member has already checked in today."
        }), 409

    schedule = AttendanceSchedule.query.filter_by(
        branch_id=member.branch_id,
        is_active=True,
    ).first()

    if not schedule:
        return jsonify({
            "success": False,
            "message": "Attendance schedule not configured."
        }), 500

    current_time = datetime.now().time()

    morning_session = (
        schedule.morning_start <= current_time <= schedule.morning_end
    )

    evening_session = (
        schedule.evening_start <= current_time <= schedule.evening_end
    )

    if not (morning_session or evening_session):
        return jsonify({
            "success": False,
            "message": "Attendance is currently closed."
        }), 403

    # Workout Schedule Validation
    try:
        validate_workout_schedule(member)
    except WorkoutScheduleError as error:
        return jsonify({
            "success": False,
            "message": error.message
        }), 403

    attendance = Attendance(
        member_id=member.id,
        branch_id=member.branch_id,
        created_by=int(get_jwt_identity()),
        attendance_method=AttendanceMethod.QR,
    )

    db.session.add(attendance)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Member has already checked in today."
        }), 409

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
            "check_in_time": attendance.check_in_time.isoformat(),
        }
    }), 201


def list_attendance():
    attendances = Attendance.query.order_by(
        Attendance.check_in_time.desc()
    ).all()

    result = []

    for attendance in attendances:
        result.append({
            "attendance_id": attendance.id,
            "member_id": attendance.member.id,
            "member_code": attendance.member.member_code,
            "employee_id": attendance.member.employee_id,
            "full_name": attendance.member.full_name,
            "branch_id": attendance.branch_id,
            "attendance_method": attendance.attendance_method.value,
            "attendance_date": attendance.attendance_date.isoformat(),
            "check_in_time": attendance.check_in_time.isoformat(),
        })

    return jsonify({
        "success": True,
        "count": len(result),
        "data": result,
    }), 200