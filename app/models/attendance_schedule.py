from datetime import datetime, timezone

from app.extensions import db

class AttendanceSchedule(db.Model):
    __tablename__ = "attendance_schedules"

    id = db.Column(db.Integer, primary_key=True)

    branch_id = db.Column(
        db.Integer,
        db.ForeignKey("branches.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    morning_start = db.Column(
        db.Time,
        nullable=False,
    )

    morning_end = db.Column(
        db.Time,
        nullable=False,
    )

    evening_start = db.Column(
        db.Time,
        nullable=False,
    )

    evening_end = db.Column(
        db.Time,
        nullable=False,
    )

    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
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

    branch = db.relationship(
        "Branch",
        back_populates="attendance_schedule",
    )

    def __repr__(self):
        return f"<AttendanceSchedule branch={self.branch_id}>"