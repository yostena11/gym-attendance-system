from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models.enums import UserRole


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(150), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(
        db.Enum(UserRole, name="user_role", native_enum=False, length=30),
        nullable=False,
    )
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    branch_id = db.Column(
        db.Integer,
        db.ForeignKey("branches.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    branch = db.relationship("Branch", back_populates="users")
    attendances_created = db.relationship(
        "Attendance",
        back_populates="created_by_user",
        foreign_keys="Attendance.created_by",
        lazy="dynamic",
    )
    membership_renewals = db.relationship(
        "MembershipRenewal",
        back_populates="renewed_by_user",
        foreign_keys="MembershipRenewal.renewed_by",
        lazy="dynamic",
    )
    workout_schedules_created = db.relationship(
        "MemberWorkoutSchedule",
        back_populates="created_by_user",
        foreign_keys="MemberWorkoutSchedule.created_by",
        lazy="dynamic",
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role.value})>"