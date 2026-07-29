import time


class Calibration:

    def __init__(self):

        # Calibration Duration (seconds)
        self.duration = 5

        self.start_time = None

        # Store Values
        self.ear_values = []
        self.mar_values = []

        # Status
        self.finished = False

        # Default Thresholds
        self.ear_threshold = 0.21
        self.mar_threshold = 0.20

    def update(self, ear, mar):

        current_time = time.time()

        # Start Timer
        if self.start_time is None:
            self.start_time = current_time

        elapsed = current_time - self.start_time

        # ============================
        # Collect Data
        # ============================

        if elapsed <= self.duration:

            if ear > 0:
                self.ear_values.append(ear)

            if mar > 0:
                self.mar_values.append(mar)

            remaining = max(
                0,
                int(self.duration - elapsed) + 1
            )

            return {

                "finished": False,

                "remaining": remaining,

                "ear_threshold": self.ear_threshold,

                "mar_threshold": self.mar_threshold

            }

        # ============================
        # Calculate Thresholds
        # ============================

        if not self.finished:

            # EAR
            if len(self.ear_values) > 0:

                average_ear = sum(self.ear_values) / len(self.ear_values)

                self.ear_threshold = average_ear * 0.75

            # MAR
            if len(self.mar_values) > 0:

                average_mar = sum(self.mar_values) / len(self.mar_values)

                self.mar_threshold = average_mar * 1.30

            self.finished = True

        return {

            "finished": True,

            "remaining": 0,

            "ear_threshold": self.ear_threshold,

            "mar_threshold": self.mar_threshold

        }

    def reset(self):

        self.start_time = None

        self.ear_values.clear()

        self.mar_values.clear()

        self.finished = False

        self.ear_threshold = 0.21

        self.mar_threshold = 0.20