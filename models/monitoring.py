from datetime import datetime, UTC

from extensions import db


class MonitoringSession(db.Model):

    __tablename__ = "monitoring_sessions"

    # ==========================
    # Primary Key
    # ==========================

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # ==========================
    # User
    # ==========================

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    # ==========================
    # Session Timing
    # ==========================

    start_time = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(UTC)
    )

    end_time = db.Column(
        db.DateTime
    )

    duration = db.Column(
        db.Float,
        default=0
    )

    # ==========================
    # Eye Statistics
    # ==========================

    blink_count = db.Column(
        db.Integer,
        default=0
    )

    avg_ear = db.Column(
        db.Float,
        default=0
    )

    # ==========================
    # Mouth Statistics
    # ==========================

    yawn_count = db.Column(
        db.Integer,
        default=0
    )

    avg_mar = db.Column(
        db.Float,
        default=0
    )

    # ==========================
    # Fatigue
    # ==========================

    fatigue_score = db.Column(
        db.Integer,
        default=0
    )

    fatigue_level = db.Column(
        db.String(20),
        default="LOW"
    )

    recommendation = db.Column(
        db.String(200)
    )

    # ==========================
    # Record Creation
    # ==========================

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(UTC)
    )