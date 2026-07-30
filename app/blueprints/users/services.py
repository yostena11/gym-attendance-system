from flask import jsonify, request
from flask_jwt_extended import get_jwt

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
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must be JSON."
        }), 400

    required = [
        "username",
        "full_name",
        "password",
        "role",
    ]

    for field in required:
        if not data.get(field):
            return jsonify({
                "success": False,
                "message": f"{field} is required."
            }), 400

    # Validate role
    try:
        role = UserRole(data["role"])
    except ValueError:
        return jsonify({
            "success": False,
            "message": "Invalid user role."
        }), 400

    claims = get_jwt()
    creator_role = UserRole(claims["role"])

    # Hierarchical authorization
    if (
        creator_role == UserRole.OPERATION_MANAGER
        and role != UserRole.RECEPTIONIST
    ):
            return jsonify({
                "success": False,
                "message": "Operation Managers can only create Receptionists."
            }), 403

    # Prevent duplicate usernames
    if User.query.filter_by(username=data["username"]).first():
        return jsonify({
            "success": False,
            "message": "Username already exists."
        }), 409

    branch = None
    branch_id = data.get("branch_id")

    if role != UserRole.ADMIN:
        if not branch_id:
            return jsonify({
                "success": False,
                "message": "branch_id is required."
            }), 400

        branch = db.session.get(Branch, branch_id)

        if not branch:
            return jsonify({
                "success": False,
                "message": "Branch not found."
            }), 404

    user = User(
        username=data["username"],
        full_name=data["full_name"],
        role=role,
        branch_id=branch.id if branch else None,
    )

    user.set_password(data["password"])

    db.session.add(user)
    db.session.commit()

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

def list_users():
    claims = get_jwt()

    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    query = User.query

    # Operation Manager can only see users in own branch
    if current_role == UserRole.OPERATION_MANAGER:
        query = query.filter_by(branch_id=current_branch_id)

    users = query.all()

    result = []

    for user in users:
        result.append({
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role.value,
            "branch_id": user.branch_id,
            "is_active": user.is_active,
        })

    return jsonify({
        "success": True,
        "count": len(result),
        "data": result,
    }), 200
    
def get_user(user_id):
    claims = get_jwt()

    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    user = db.session.get(User, user_id)

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found."
        }), 404

    if not can_manage_user(
        current_role,
        current_branch_id,
        user,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to view this user."
        }), 403

    return jsonify({
        "success": True,
        "data": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role.value,
            "branch_id": user.branch_id,
            "is_active": user.is_active,
            "created_at": user.created_at.isoformat(),
            "updated_at": user.updated_at.isoformat(),
        }
    }), 200

def update_user(user_id):
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must be JSON."
        }), 400

    claims = get_jwt()

    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    user = db.session.get(User, user_id)

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found."
        }), 404

    # Authorization
    if not can_manage_user(
        current_role,
        current_branch_id,
        user,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to update this user."
        }), 403

    # Update full name
    if "full_name" in data:
        user.full_name = data["full_name"]

    # Update active status
    if "is_active" in data:
        user.is_active = bool(data["is_active"])

    # Update role
    if "role" in data:
        try:
            new_role = UserRole(data["role"])
        except ValueError:
            return jsonify({
                "success": False,
                "message": "Invalid role."
            }), 400

        if not can_change_role(
            current_role,
            user,
            new_role,
        ):
            return jsonify({
                "success": False,
                "message": "You are not allowed to change user roles."
            }), 403

        user.role = new_role

    # Update branch
    if "branch_id" in data:

        branch = db.session.get(Branch, data["branch_id"])

        if not branch:
            return jsonify({
                "success": False,
                "message": "Branch not found."
            }), 404

        if not can_change_branch(
            current_role,
            current_branch_id,
            user,
            branch.id,
        ):
            return jsonify({
                "success": False,
                "message": "You are not allowed to change user branch."
            }), 403

        user.branch_id = branch.id

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "User updated successfully.",
        "data": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role.value,
            "branch_id": user.branch_id,
            "is_active": user.is_active,
        }
    }), 200

def update_status(user_id):
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must be JSON."
        }), 400

    claims = get_jwt()

    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    user = db.session.get(User, user_id)

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found."
        }), 404

    # Authorization
    if not can_manage_user(
        current_role,
        current_branch_id,
        user,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to update this user."
        }), 403

    # Update active status
    if "is_active" in data:
        user.is_active = bool(data["is_active"])

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "User status updated successfully.",
        "data": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role.value,
            "branch_id": user.branch_id,
            "is_active": user.is_active,
        }
    }), 200

def reset_password(user_id):

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must be JSON."
        }), 400

    new_password = data.get("new_password")

    if not new_password:
        return jsonify({
            "success": False,
            "message": "new_password is required."
        }), 400

    claims = get_jwt()

    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    target_user = db.session.get(User, user_id)

    if not target_user:
        return jsonify({
            "success": False,
            "message": "User not found."
        }), 404

    if not can_reset_password(
        current_role,
        current_branch_id,
        target_user,
    ):
        return jsonify({
            "success": False,
            "message": "You are not allowed to reset this user's password."
        }), 403

    target_user.set_password(new_password)

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Password reset successfully."
    }), 200