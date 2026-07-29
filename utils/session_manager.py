from datetime import datetime, UTC

from models.monitoring import MonitoringSession

from extensions import db

class SessionManager:

    def __init__(self):

        self.session = None
        self.start_time = None
        self.is_running = False

    # =====================================
    # Start Monitoring
    # =====================================

    def start(self, user_id):

        if self.is_running:
            return

        self.start_time = datetime.now(UTC)

        self.session = MonitoringSession(
            user_id=user_id,
            start_time=self.start_time
        )

        self.is_running = True

    # =====================================
    # Stop Monitoring
    # =====================================

    def stop(
        self,
        blink_count,
        yawn_count,
        avg_ear,
        avg_mar,
        fatigue_score,
        fatigue_level,
        recommendation
    ):

        if not self.is_running or self.session is None:
            return

        end_time = datetime.now(UTC)

        self.session.end_time = end_time

        self.session.duration = (
            end_time - self.start_time
        ).total_seconds()

        self.session.blink_count = blink_count
        self.session.yawn_count = yawn_count
        self.session.avg_ear = avg_ear
        self.session.avg_mar = avg_mar
        self.session.fatigue_score = fatigue_score
        self.session.fatigue_level = fatigue_level
        self.session.recommendation = recommendation

        print("=" * 50)
        print("ADDING SESSION TO DATABASE")
        print("=" * 50)

        db.session.add(self.session)

        db.session.commit()

        print("=" * 50)
        print("SESSION SAVED SUCCESSFULLY")
        print("=" * 50)

        self.session = None
        self.start_time = None
        self.is_running = False