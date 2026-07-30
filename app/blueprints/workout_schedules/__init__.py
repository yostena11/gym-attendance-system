from flask import Blueprint

workout_schedules_bp = Blueprint("workout_schedules", __name__)

from app.blueprints.workout_schedules import routes