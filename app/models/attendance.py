from datetime import datetime, timezone

from app.extensions import db
from app.models.enums import AttendanceMethod


class Attendance(db.Model):
    __tablename__ = "attendances"
    __table_args__ = (
        db.UniqueConstraint(
            "member_id",
            "attendance_date",
            name="uq_member_attendance_per_day",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(
        db.Integer,
        db.ForeignKey("members.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    branch_id = db.Column(
        db.Integer,
        db.ForeignKey("branches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    attendance_method = db.Column(
    db.Enum(
        AttendanceMethod,
        name="attendance_method",
        native_enum=False,
    ),
    nullable=False,
    default=AttendanceMethod.QR,
)
    attendance_date = db.Column(
        db.Date,
        default=lambda: datetime.now(timezone.utc).date(),
        nullable=False,
        index=True,
    )
    check_in_time = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    member = db.relationship("Member", back_populates="attendances")
    branch = db.relationship("Branch", back_populates="attendances")
    created_by_user = db.relationship(
        "User",
        back_populates="attendances_created",
        foreign_keys=[created_by],
    )

    def __repr__(self) -> str:
        return (
            f"<Attendance member_id={self.member_id} "
            f"branch_id={self.branch_id} check_in={self.check_in_time}>"
        )
