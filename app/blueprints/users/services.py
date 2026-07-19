from flask import jsonify, request
from flask_jwt_extended import get_jwt
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.user import User
from app.models.branch import Branch
from app.models.enums import UserRole
from app.security.permissions import (
    can_manage_user,
    can_change_role,
    can_change_branch,
    can_reset_password,
)

def create_user():
    # ... unchanged validation, role checks, duplicate username check ...

    user = User(
        username=data["username"],
        full_name=data["full_name"],
        role=role,
        branch_id=branch.id if branch else None,
    )

    user.set_password(data["password"])

    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Username already exists."
        }), 409

    return jsonify({
        "success": True,
        "message": "User created successfully.",
        "data": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role.value,
            "branch_id": user.branch_id,
        }
    }), 201

# ... list_users, get_user, update_user, update_status unchanged ...

def reset_password(user_id):
    # ... unchanged validation and authorization ...

    target_user.set_password(new_password)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "success": True,
        "message": "Password reset successfully."
    }), 200