from datetime import datetime, timezone

from app.extensions import db


class Branch(db.Model):
    __tablename__ = "branches"

    id = db.Column(db.Integer, primary_key=True)

    branch_code = db.Column(db.String(20), unique=True, nullable=False, index=True)

    name = db.Column(db.String(150), nullable=False)

    address = db.Column(db.String(255), nullable=False)

    is_active = db.Column(db.Boolean, default=True, nullable=False)

    attendances = db.relationship("Attendance", back_populates="branch")

    attendance_schedule = db.relationship("AttendanceSchedule", back_populates="branch")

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

    users = db.relationship(
    "User",
    back_populates="branch",
    lazy="dynamic",
    )

    members = db.relationship(
    "Member",
    back_populates="branch",
    lazy="dynamic",
    )

attendances = db.relationship(
"Attendance",
back_populates="branch",
cascade="all, delete-orphan",
lazy="dynamic",
)

attendance_schedule = db.relationship(
    "AttendanceSchedule",
    back_populates="branch",
    uselist=False,
)

def __repr__(self):
        return f"<Branch {self.branch_code} - {self.name}>"