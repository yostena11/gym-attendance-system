from flask import jsonify, request
from flask_jwt_extended import get_jwt, get_jwt_identity
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.member import Member
from app.models.member_workout_schedule import MemberWorkoutSchedule
from app.models.enums import DayOfWeek, WorkoutSession, UserRole
from app.security.permissions import (
    can_view_workout_schedule,
    can_manage_workout_schedule,
)


def create_schedule(member_id):
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must be JSON."
        }), 400

    required = ["day_of_week", "session"]

    for field in required:
        if not data.get(field):
            return jsonify({
                "success": False,
                "message": f"{field} is required."
            }), 400

    try:
        day_of_week = DayOfWeek(data["day_of_week"])
    except ValueError:
        return jsonify({
            "success": False,
            "message": "Invalid day_of_week."
        }), 400

    try:
        session = WorkoutSession(data["session"])
    except ValueError:
        return jsonify({
            "success": False,
            "message": "Invalid session."
        }), 400

    claims = get_jwt()
    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    member = db.session.get(Member, member_id)

    if not member:
        return jsonify({
            "success": False,
            "message": "Member not found."
        }), 404

    if not can_manage_workout_schedule(
        current_role,
        current_branch_id,
        member,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to manage this member's workout schedule."
        }), 403

    # The unique constraint is on (member_id, day_of_week, session) only —
    # it does not distinguish active from inactive rows. So a matching row
    # here, active or not, is the only row that can ever occupy this slot.
    existing = MemberWorkoutSchedule.query.filter_by(
        member_id=member.id,
        day_of_week=day_of_week,
        session=session,
    ).first()

    if existing:
        if existing.is_active:
            return jsonify({
                "success": False,
                "message": (
                    f"This member already has a schedule entry for "
                    f"{day_of_week.value} {session.value}."
                )
            }), 409

        # Inactive match found — reactivate it instead of attempting to
        # insert a second row, which would violate the unique constraint.
        existing.is_active = True
        existing.created_by = int(get_jwt_identity())

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify({
                "success": False,
                "message": (
                    f"This member already has a schedule entry for "
                    f"{day_of_week.value} {session.value}."
                )
            }), 409

        return jsonify({
            "success": True,
            "message": "Workout schedule entry reactivated successfully.",
            "data": {
                "id": existing.id,
                "member_id": existing.member_id,
                "day_of_week": existing.day_of_week.value,
                "session": existing.session.value,
                "is_active": existing.is_active,
                "created_by": existing.created_by,
                "created_at": existing.created_at.isoformat(),
            }
        }), 200

    schedule = MemberWorkoutSchedule(
        member_id=member.id,
        day_of_week=day_of_week,
        session=session,
        created_by=int(get_jwt_identity()),
    )

    db.session.add(schedule)

    try:
        db.session.commit()
    except IntegrityError:
        # Database unique constraint as final protection against a race
        # (e.g. two concurrent requests both finding no existing row).
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": (
                f"This member already has a schedule entry for "
                f"{day_of_week.value} {session.value}."
            )
        }), 409

    return jsonify({
        "success": True,
        "message": "Workout schedule entry created successfully.",
        "data": {
            "id": schedule.id,
            "member_id": schedule.member_id,
            "day_of_week": schedule.day_of_week.value,
            "session": schedule.session.value,
            "is_active": schedule.is_active,
            "created_by": schedule.created_by,
            "created_at": schedule.created_at.isoformat(),
        }
    }), 201


def list_schedules(member_id):
    claims = get_jwt()
    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    member = db.session.get(Member, member_id)

    if not member:
        return jsonify({
            "success": False,
            "message": "Member not found."
        }), 404

    if not can_view_workout_schedule(
        current_role,
        current_branch_id,
        member,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to view this member's workout schedule."
        }), 403

    schedules = member.workout_schedules.filter_by(
        is_active=True,
    ).order_by(
        MemberWorkoutSchedule.day_of_week.asc()
    ).all()

    result = []

    for schedule in schedules:
        result.append({
            "id": schedule.id,
            "member_id": schedule.member_id,
            "day_of_week": schedule.day_of_week.value,
            "session": schedule.session.value,
            "is_active": schedule.is_active,
            "created_by": schedule.created_by,
            "created_at": schedule.created_at.isoformat(),
        })

    return jsonify({
        "success": True,
        "count": len(result),
        "data": result,
    }), 200


def update_schedule(schedule_id):
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must be JSON."
        }), 400

    schedule = db.session.get(MemberWorkoutSchedule, schedule_id)

    if not schedule:
        return jsonify({
            "success": False,
            "message": "Workout schedule entry not found."
        }), 404

    member = db.session.get(Member, schedule.member_id)

    if not member:
        return jsonify({
            "success": False,
            "message": "Member not found."
        }), 404

    claims = get_jwt()
    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    if not can_manage_workout_schedule(
        current_role,
        current_branch_id,
        member,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to manage this member's workout schedule."
        }), 403

    new_day = schedule.day_of_week
    new_session = schedule.session

    if "day_of_week" in data:
        try:
            new_day = DayOfWeek(data["day_of_week"])
        except ValueError:
            return jsonify({
                "success": False,
                "message": "Invalid day_of_week."
            }), 400

    if "session" in data:
        try:
            new_session = WorkoutSession(data["session"])
        except ValueError:
            return jsonify({
                "success": False,
                "message": "Invalid session."
            }), 400

    if (new_day, new_session) != (schedule.day_of_week, schedule.session):
        duplicate = MemberWorkoutSchedule.query.filter(
            MemberWorkoutSchedule.member_id == schedule.member_id,
            MemberWorkoutSchedule.day_of_week == new_day,
            MemberWorkoutSchedule.session == new_session,
            MemberWorkoutSchedule.id != schedule.id,
        ).first()

        if duplicate:
            if duplicate.is_active:
                return jsonify({
                    "success": False,
                    "message": (
                        f"This member already has a schedule entry for "
                        f"{new_day.value} {new_session.value}."
                    )
                }), 409

            # The target slot is occupied by an inactive row belonging to
            # this member. We cannot move the current row onto that slot
            # (it would violate the unique constraint), so we reactivate
            # the existing dormant row instead — the same rule used in
            # create_schedule(). The row being patched (schedule_id) is
            # left untouched.
            duplicate.is_active = True
            duplicate.created_by = int(get_jwt_identity())

            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                return jsonify({
                    "success": False,
                    "message": (
                        f"This member already has a schedule entry for "
                        f"{new_day.value} {new_session.value}."
                    )
                }), 409

            return jsonify({
                "success": True,
                "message": "Workout schedule entry reactivated successfully.",
                "data": {
                    "id": duplicate.id,
                    "member_id": duplicate.member_id,
                    "day_of_week": duplicate.day_of_week.value,
                    "session": duplicate.session.value,
                    "is_active": duplicate.is_active,
                    "created_by": duplicate.created_by,
                    "created_at": duplicate.created_at.isoformat(),
                }
            }), 200

    schedule.day_of_week = new_day
    schedule.session = new_session

    if "is_active" in data:
        schedule.is_active = bool(data["is_active"])

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": (
                f"This member already has a schedule entry for "
                f"{new_day.value} {new_session.value}."
            )
        }), 409

    return jsonify({
        "success": True,
        "message": "Workout schedule entry updated successfully.",
        "data": {
            "id": schedule.id,
            "member_id": schedule.member_id,
            "day_of_week": schedule.day_of_week.value,
            "session": schedule.session.value,
            "is_active": schedule.is_active,
        }
    }), 200


def deactivate_schedule(schedule_id):
    """
    Soft-deletes a workout schedule entry by setting is_active to False.
    The record is never physically removed, preserving historical
    scheduling data for future reporting and auditing.
    """
    schedule = db.session.get(MemberWorkoutSchedule, schedule_id)

    if not schedule:
        return jsonify({
            "success": False,
            "message": "Workout schedule entry not found."
        }), 404

    member = db.session.get(Member, schedule.member_id)

    if not member:
        return jsonify({
            "success": False,
            "message": "Member not found."
        }), 404

    claims = get_jwt()
    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    if not can_manage_workout_schedule(
        current_role,
        current_branch_id,
        member,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to manage this member's workout schedule."
        }), 403

    schedule.is_active = False

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "success": True,
        "message": "Workout schedule deactivated successfully."
    }), 200