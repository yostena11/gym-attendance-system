from flask_jwt_extended import jwt_required

from app.blueprints.workout_schedules import workout_schedules_bp
from app.blueprints.workout_schedules.services import (
    create_schedule,
    list_schedules,
    update_schedule,
    delete_schedule,
)
from app.models.enums import UserRole
from app.security.decorators import roles_required


@workout_schedules_bp.route("/members/<int:member_id>/workout-schedules", methods=["POST"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
)
def add_workout_schedule(member_id):
    return create_schedule(member_id)


@workout_schedules_bp.route("/members/<int:member_id>/workout-schedules", methods=["GET"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
    UserRole.RECEPTIONIST.value,
)
def get_workout_schedules(member_id):
    return list_schedules(member_id)


@workout_schedules_bp.route("/workout-schedules/<int:schedule_id>", methods=["PATCH"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
)
def patch_workout_schedule(schedule_id):
    return update_schedule(schedule_id)


@workout_schedules_bp.route("/workout-schedules/<int:schedule_id>", methods=["DELETE"])
@jwt_required()
@roles_required(
    UserRole.ADMIN.value,
    UserRole.OPERATION_MANAGER.value,
)
def remove_workout_schedule(schedule_id):
    return delete_schedule(schedule_id)