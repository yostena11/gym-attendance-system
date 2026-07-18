from flask import request, jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity
from datetime import date, datetime
from app.utils.date_utils import add_months

from app.extensions import db
from app.models.member import Member
from app.models.membership_renewal import MembershipRenewal
from app.models.enums import MemberStatus, UserRole
from app.security.permissions import (
    can_manage_member,
    can_change_member_status,
)
from app.models.branch import Branch


def create_member():
    data = request.get_json()

    # 1. Check required fields
    required = [
        "member_code",
        "employee_id",
        "full_name",
        "phone",
        "membership_start",
        "membership_end",
        "branch_id",
    ]

    for field in required:
        if field not in data or str(data[field]).strip() == "":
            return jsonify({
                "success": False,
                "message": f"{field} is required"
            }), 400

    # 2. Check branch exists
    branch = db.session.get(
        Branch,
        data["branch_id"],
    )
    if not branch:
        return jsonify({
            "success": False,
            "message": "Branch not found"
        }), 404

    # 3. Check duplicates
    if Member.query.filter_by(member_code=data["member_code"]).first():
        return jsonify({"success": False, "message": "Member code exists"}), 409

    if Member.query.filter_by(employee_id=data["employee_id"]).first():
        return jsonify({"success": False, "message": "Employee ID exists"}), 409

    if Member.query.filter_by(phone=data["phone"]).first():
        return jsonify({"success": False, "message": "Phone exists"}), 409

    # 4. Validate dates
    start = datetime.strptime(data["membership_start"], "%Y-%m-%d").date()
    end = datetime.strptime(data["membership_end"], "%Y-%m-%d").date()

    if end <= start:
        return jsonify({
            "success": False,
            "message": "Invalid membership dates"
        }), 400

    # 5. Create member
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
    db.session.commit()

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
    
def search_members():

    claims = get_jwt()

    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    employee_id = request.args.get("employee_id")
    member_code = request.args.get("member_code")
    phone = request.args.get("phone")
    q = request.args.get("q")

    query = Member.query

    # Branch restriction
    if current_role != UserRole.ADMIN:
        query = query.filter_by(branch_id=current_branch_id)

    # Search priority

    if employee_id:
        query = query.filter(
            Member.employee_id == employee_id
        )

    elif member_code:
        query = query.filter(
            Member.member_code == member_code
        )

    elif phone:
        query = query.filter(
            Member.phone.ilike(f"%{phone}%")
        )

    elif q:
        query = query.filter(
            Member.full_name.ilike(f"%{q}%")
        )

    else:
        return jsonify({
            "success": False,
            "message": (
                "Provide one of: "
                "employee_id, member_code, phone or q."
            )
        }), 400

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
    
def get_member(member_id):

    claims = get_jwt()

    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    member = db.session.get(Member, member_id)

    if not member:
        return jsonify({
            "success": False,
            "message": "Member not found."
        }), 404

    if not can_manage_member(
        current_role,
        current_branch_id,
        member,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to view this member."
        }), 403

    return jsonify({
        "success": True,
        "data": {
            "id": member.id,
            "member_code": member.member_code,
            "employee_id": member.employee_id,
            "full_name": member.full_name,
            "phone": member.phone,
            "branch_id": member.branch_id,
            "status": member.status.value,
            "membership_start": member.membership_start.isoformat(),
            "membership_end": member.membership_end.isoformat(),
        }
    }), 200
    
def update_member(member_id):

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must be JSON."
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

    if not can_manage_member(
        current_role,
        current_branch_id,
        member,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to update this member."
        }), 403

    if "full_name" in data:
        member.full_name = data["full_name"]

    if "phone" in data:
        member.phone = data["phone"]

    if "membership_end" in data:

        try:
            new_membership_end = date.fromisoformat(
                data["membership_end"]
            )

        except ValueError:
            return jsonify({
                "success": False,
                "message": "membership_end must be in YYYY-MM-DD format."
            }), 400

        # Business Rule Validation
        if new_membership_end < member.membership_start:
            return jsonify({
                "success": False,
                "message": (
                    "Membership end date cannot be earlier than "
                    "membership start date."
                )
            }), 400

        member.membership_end = new_membership_end

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Member updated successfully.",
        "data": {
            "id": member.id,
            "full_name": member.full_name,
            "phone": member.phone,
            "membership_end": member.membership_end.isoformat(),
        }
    }), 200
    
def update_member_status(member_id):

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must be JSON."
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

    if not can_change_member_status(
        current_role,
        current_branch_id,
        member,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to change member status."
        }), 403

    try:
        status = MemberStatus(data["status"])
    except (KeyError, ValueError):
        return jsonify({
            "success": False,
            "message": "Invalid member status."
        }), 400

    member.status = status

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Member status updated successfully.",
        "data": {
            "member_id": member.id,
            "status": member.status.value,
        }
    }), 200
    
def renew_membership(member_id):

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body must be JSON."
        }), 400

    months = data.get("months")

    if not isinstance(months, int) or months <= 0:
        return jsonify({
            "success": False,
            "message": "months must be a positive integer."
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

    if not can_manage_member(
        current_role,
        current_branch_id,
        member,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to renew this member."
        }), 403

    today = date.today()

    old_membership_end = member.membership_end

    # Determine renewal base date
    if member.membership_end < today:
        renewal_base = today
    else:
        renewal_base = member.membership_end

    member.membership_end = add_months(
        renewal_base,
        months,
    )

    # Only expired members become active again
    if member.status == MemberStatus.EXPIRED:
        member.status = MemberStatus.ACTIVE

    renewal = MembershipRenewal(
        member_id=member.id,
        renewed_by=int(get_jwt_identity()),
        old_membership_end=old_membership_end,
        new_membership_end=member.membership_end,
        months=months,
    )
    db.session.add(renewal)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Membership renewed successfully.",
        "data": {
            "member_id": member.id,
            "member_code": member.member_code,
            "membership_end": member.membership_end.isoformat(),
            "status": member.status.value,
        }
    }), 200


def list_membership_renewals(member_id):

    claims = get_jwt()

    current_role = UserRole(claims["role"])
    current_branch_id = claims.get("branch_id")

    member = db.session.get(Member, member_id)

    if not member:
        return jsonify({
            "success": False,
            "message": "Member not found."
        }), 404

    if not can_manage_member(
        current_role,
        current_branch_id,
        member,
    ):
        return jsonify({
            "success": False,
            "message": "You are not authorized to view this member's renewal history."
        }), 403

    renewals = (
        member.renewals
        .order_by(MembershipRenewal.created_at.desc())
        .all()
    )

    result = []

    for renewal in renewals:
        result.append({
            "id": renewal.id,
            "months": renewal.months,
            "old_membership_end": renewal.old_membership_end.isoformat(),
            "new_membership_end": renewal.new_membership_end.isoformat(),
            "renewed_by": renewal.renewed_by,
            "created_at": renewal.created_at.isoformat(),
        })

    return jsonify({
        "success": True,
        "count": len(result),
        "data": result,
    }), 200