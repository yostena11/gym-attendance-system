from datetime import date, datetime

from app.extensions import db
from app.models.attendance import Attendance
from app.models.attendance_schedule import AttendanceSchedule
from app.models.member import Member
from app.models.user import User
from app.models.enums import AttendanceMethod, MemberStatus, UserRole


# ---------------------------------------------------------------------------
# Exceptions
#
# Services raise these instead of returning HTTP responses. The route layer
# is responsible for translating them into the standardized JSON envelope
# and HTTP status code.
# ---------------------------------------------------------------------------

class AttendanceError(Exception):
    """Base exception for attendance business rule violations."""

    status_code = 400

    def __init__(self, message):
        super().__init__(message)
        self.message = message


class MembershipExpiredError(AttendanceError):
    status_code = 403


class MemberNotActiveError(AttendanceError):
    status_code = 403


class BranchAccessError(AttendanceError):
    status_code = 403


class DuplicateAttendanceError(AttendanceError):
    status_code = 409


class ScheduleNotConfiguredError(AttendanceError):
    status_code = 500


class AttendanceClosedError(AttendanceError):
    status_code = 403


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def find_member_by_qr(qr_token):
    """Look up a member by their QR token. Returns None if not found."""
    return Member.query.filter_by(qr_token=qr_token).first()

def find_member_by_employee_id(employee_id):
    """Look up a member by their Employee ID. Returns None if not found."""
    return Member.query.filter_by(employee_id=employee_id).first()

def validate_member_status(member):
    """
    Ensures the member's membership has not expired and their status
    is ACTIVE.
    """
    today = date.today()

    if member.membership_end < today:
        raise MembershipExpiredError("Membership has expired.")

    if member.status != MemberStatus.ACTIVE:
        raise MemberNotActiveError(f"Member is {member.status.value}.")


def validate_branch_access(member, user_id):
    """
    Ensures the acting user is allowed to record attendance for this
    member's branch. Admins may act on any branch; all other roles are
    restricted to their own branch.
    """
    user = db.session.get(User, user_id)

    if user is None:
        raise BranchAccessError("Acting user not found.")

    if user.role == UserRole.ADMIN:
        return

    if user.branch_id != member.branch_id:
        raise BranchAccessError("Member belongs to another branch.")


def check_duplicate_attendance(member_id):
    """Ensures the member has not already checked in today."""
    today = date.today()

    existing = Attendance.query.filter_by(
        member_id=member_id,
        attendance_date=today,
    ).first()

    if existing:
        raise DuplicateAttendanceError("Member has already checked in today.")


def validate_attendance_schedule(branch_id):
    """
    Ensures the branch has an active schedule configured and that the
    current time falls within a morning or evening session.
    """
    schedule = AttendanceSchedule.query.filter_by(
        branch_id=branch_id,
        is_active=True,
    ).first()

    if not schedule:
        raise ScheduleNotConfiguredError("Attendance schedule not configured.")

    current_time = datetime.now().time()

    morning_session = schedule.morning_start <= current_time <= schedule.morning_end
    evening_session = schedule.evening_start <= current_time <= schedule.evening_end

    if not (morning_session or evening_session):
        raise AttendanceClosedError("Attendance is currently closed.")


# ---------------------------------------------------------------------------
# Core service
# ---------------------------------------------------------------------------

def record_attendance(member, user_id, attendance_method):
    """
    Validates all attendance business rules and creates an Attendance
    record for the given member.

    Raises an AttendanceError subclass if any rule fails.
    Returns the created Attendance object on success.
    """
    validate_member_status(member)
    validate_branch_access(member, user_id)
    check_duplicate_attendance(member.id)
    validate_attendance_schedule(member.branch_id)

    attendance = Attendance(
        member_id=member.id,
        branch_id=member.branch_id,
        created_by=user_id,
        attendance_method=attendance_method,
    )

    db.session.add(attendance)
    db.session.commit()

    return attendance


def list_attendance():
    """Returns all attendance records, most recent first."""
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

    return result
