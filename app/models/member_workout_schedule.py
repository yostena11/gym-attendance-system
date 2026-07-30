from datetime import datetime, timezone

from app.extensions import db
from app.models.enums import DayOfWeek, WorkoutSession


class MemberWorkoutSchedule(db.Model):
    __tablename__ = "member_workout_schedules"
    __table_args__ = (
        db.UniqueConstraint(
            "member_id",
            "day_of_week",
            "session",
            name="uq_member_day_session",
        ),
        db.Index(
            "ix_member_workout_schedules_day_session",
            "day_of_week",
            "session",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)

    member_id = db.Column(
        db.Integer,
        db.ForeignKey("members.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    day_of_week = db.Column(
        db.Enum(
            DayOfWeek,
            name="day_of_week",
            native_enum=False,
            length=20,
        ),
        nullable=False,
    )

    session = db.Column(
        db.Enum(
            WorkoutSession,
            name="workout_session",
            native_enum=False,
            length=20,
        ),
        nullable=False,
    )

    is_active = db.Column(db.Boolean, default=True, nullable=False)

    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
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

    member = db.relationship(
        "Member",
        back_populates="workout_schedules",
    )

    created_by_user = db.relationship(
        "User",
        back_populates="workout_schedules_created",
        foreign_keys=[created_by],
    )

    def __repr__(self) -> str:
        return (
            f"<MemberWorkoutSchedule member_id={self.member_id} "
            f"{self.day_of_week.value} {self.session.value}>"
        )