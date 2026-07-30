from flask import Flask 


from app.blueprints.attendance import attendance_bp
from app.blueprints.auth import auth_bp
from app.blueprints.branches import branches_bp
from app.blueprints.members import members_bp
from app.blueprints.users import users_bp
from app.blueprints.workout_schedules import workout_schedules_bp
    

def register_blueprints(app: Flask) -> None:
    app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")
    app.register_blueprint(branches_bp, url_prefix="/api/v1/branches")
    app.register_blueprint(members_bp, url_prefix="/api/v1/members")
    app.register_blueprint(workout_schedules_bp, url_prefix="/api/v1/workout-schedules")
    app.register_blueprint(attendance_bp, url_prefix="/api/v1/attendance")
    app.register_blueprint(users_bp, url_prefix="/api/v1/users")