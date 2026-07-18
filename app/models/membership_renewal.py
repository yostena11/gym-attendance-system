from datetime import datetime, timezone

from app.extensions import db


class MembershipRenewal(db.Model):
    __tablename__ = "membership_renewals"

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(
        db.Integer,
        db.ForeignKey("members.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    renewed_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    old_membership_end = db.Column(db.Date, nullable=False)
    new_membership_end = db.Column(db.Date, nullable=False)
    months = db.Column(db.Integer, nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    member = db.relationship("Member", back_populates="renewals")
    renewed_by_user = db.relationship(
        "User",
        back_populates="membership_renewals",
        foreign_keys=[renewed_by],
    )

    def __repr__(self) -> str:
        return (
            f"<MembershipRenewal member_id={self.member_id} "
            f"months={self.months}>"
        )
