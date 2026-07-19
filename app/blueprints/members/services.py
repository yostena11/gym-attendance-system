from flask import request, jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity
from datetime import date, datetime
from app.utils.date_utils import add_months
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.member import Member
from app.models.membership_renewal import MembershipRenewal
from app.models.enums import MemberStatus, UserRole
from app.security.permissions import (
    can_manage_member,
    can_change_member_status,
    can_create_member,
)
from app.models.branch import Branch


def create_member():
    data = request.get_json()

    # ... unchanged required-field validation ...

    branch = db.session.get(Branch, data["branch_id"])
    if not branch:
        return jsonify({
            "success": False,
            "message": "Branch not found"
        }), 404

    claims = get_jwt()
    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    if not can_create_member(current_role, current_branch_id, branch.id):
        return jsonify({
            "success": False,
            "message": "You are not authorized to create members in this branch."
        }), 403

    # ... unchanged duplicate checks (member_code, employee_id, phone) ...
    # ... unchanged date validation ...

    member = Member(
        member_code=data["member_code"],
        employee_id=data["employee_id"],
        full_name=data["full_name"],
        phone=data["phone"],
        membership_start=start,
        membership_end=end,
        branch_id=data["branch_id"],
    )

    db.session.add(member)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "A member with this data already exists."
        }), 409

    return jsonify({
        "success": True,
        "message": "Member created successfully",
        "data": {
            "id": member.id,
            "member_code": member.member_code,
            "full_name": member.full_name,
            "phone": member.phone
        }
    }), 201
    
def list_members():

    claims = get_jwt()

    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    query = Member.query

    if current_role != UserRole.ADMIN:
        query = query.filter_by(branch_id=current_branch_id)

    members = query.all()

    result = []

    for member in members:
        result.append({
            "id": member.id,
            "member_code": member.member_code,
            "employee_id": member.employee_id,
            "full_name": member.full_name,
            "phone": member.phone,
            "branch_id": member.branch_id,
            "status": member.status.value,
        })

    return jsonify({
        "success": True,
        "count": len(result),
        "data": result,
    }), 200