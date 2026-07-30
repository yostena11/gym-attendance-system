from app.models.enums import UserRole


def can_manage_user(current_role, current_branch_id, target_user):
    """
    Determines whether the current user can manage the target user.
    """

    if current_role == UserRole.ADMIN:
        return True

    if current_role == UserRole.OPERATION_MANAGER:

        if target_user.branch_id != current_branch_id:
            return False

        return target_user.role == UserRole.RECEPTIONIST

    return False


def can_change_role(current_role, target_user, new_role):
    """
    Determines whether the current user may change another user's role.
    """

    if current_role == UserRole.ADMIN:
        return True

    # Operation Managers cannot change roles
    return False


def can_change_branch(
    current_role,
    current_branch_id,
    target_user,
    new_branch_id,
):
    """
    Determines whether the current user may transfer users between branches.
    """

    if current_role == UserRole.ADMIN:
        return True

    return False

def can_change_status(
    current_role,
    current_branch_id,
    target_user,
    ):
    if current_role == UserRole.ADMIN:
        return True

    if current_role == UserRole.OPERATION_MANAGER:
        return (
            target_user.role == UserRole.RECEPTIONIST
            and target_user.branch_id == current_branch_id
        )

    return False

def can_reset_password(current_role, current_branch_id, target_user):
    """
    Determines whether the current user may reset another user's password.
    """

    if current_role == UserRole.ADMIN:

        # Admin cannot reset another Admin's password.
        return target_user.role != UserRole.ADMIN

    if current_role == UserRole.OPERATION_MANAGER:

        return (
            target_user.role == UserRole.RECEPTIONIST
            and target_user.branch_id == current_branch_id
        )

    return False

def can_manage_member(current_role, current_branch_id, member):
    """
    Determines whether the current user may view or update a member.
    """

    if current_role == UserRole.ADMIN:
        return True

    if current_role in (
        UserRole.OPERATION_MANAGER,
        UserRole.RECEPTIONIST,
    ):
        return member.branch_id == current_branch_id

    return False


def can_change_member_status(current_role, current_branch_id, member):
    """
    Determines whether the current user may suspend or activate a member.
    """

    if current_role == UserRole.ADMIN:
        return True

    if current_role == UserRole.OPERATION_MANAGER:
        return member.branch_id == current_branch_id

    return False

def can_view_workout_schedule(current_role, current_branch_id, member):
    """
    Determines whether the current user may view a member's workout
    schedule. All three roles may view a member's schedule, subject to
    the same branch restriction already used for member management.
    """
    return can_manage_member(current_role, current_branch_id, member)


def can_manage_workout_schedule(current_role, current_branch_id, member):
    """
    Determines whether the current user may create, update, or delete
    workout schedule entries for the given member. Reuses the same
    branch-scoping rule as member management (Admin unrestricted,
    Operation Manager restricted to their own branch), but excludes
    Receptionist entirely, since Receptionists have read-only access
    to workout schedules.
    """
    if current_role == UserRole.RECEPTIONIST:
        return False

    return can_manage_member(current_role, current_branch_id, member)
