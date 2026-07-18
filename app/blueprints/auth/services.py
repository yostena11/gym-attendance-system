from flask import jsonify, request
from flask_jwt_extended import create_access_token

from app.models import User


def login():
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must be JSON."
        }), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username and password are required."
        }), 400

    user = User.query.filter_by(username=username).first()

    if user is None or not user.check_password(password):
        return jsonify({
            "success": False,
            "message": "Invalid username or password."
        }), 401

    if not user.is_active:
        return jsonify({
            "success": False,
            "message": "Your account has been disabled."
        }), 403

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "username": user.username,
            "role": user.role.value,
            "branch_id": user.branch_id,
        },
    )

    return jsonify({
        "success": True,
        "message": "Login successful.",
        "data": {
            "access_token": access_token,
            "user": {
                "id": user.id,
                "username": user.username,
                "full_name": user.full_name,
                "role": user.role.value,
                "branch_id": user.branch_id,
            },
        },
    }), 200