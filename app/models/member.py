import uuid
from datetime import datetime, timezone

from app.extensions import db
from app.models.enums import MemberStatus


class Member(db.Model):
    __tablename__ = "members"

    id = db.Column(db.Integer, primary_key=True)
    member_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    employee_id = db.Column(db.String(6), unique=True, nullable=False, index=True)
    qr_token = db.Column( db.String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()), index=True)
    full_name = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20),  nullable=False)
    membership_start = db.Column(db.Date, nullable=False)
    membership_end = db.Column(db.Date, nullable=False)
    status = db.Column(
        db.Enum(MemberStatus, name="member_status", native_enum=False),
        nullable=False,
        default=MemberStatus.ACTIVE,
    )
    branch_id = db.Column(
        db.Integer,
        db.ForeignKey("branches.id", ondelete="RESTRICT"),
        nullable=False,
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

    branch = db.relationship("Branch", back_populates="members")
    attendances = db.relationship(
        "Attendance",
        back_populates="member",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    renewals = db.relationship(
        "MembershipRenewal",
        back_populates="member",
        lazy="dynamic",
    )
    workout_schedules = db.relationship(
        "MemberWorkoutSchedule",
        back_populates="member",
        lazy="dynamic",
    )

    def __repr__(self) -> str:
        return f"<Member {self.member_code} ({self.full_name})>"