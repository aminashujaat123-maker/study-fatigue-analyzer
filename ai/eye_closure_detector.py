import time


class EyeClosureDetector:

    def __init__(self):

        # Default threshold (Calibration ke baad automatically update ho jayega)
        self.threshold = 0.21

        # Grace period (MediaPipe agar 1-2 frames miss kare)
        self.GRACE_PERIOD = 0.30

        # Status timings
        self.DROWSY_TIME = 1.5
        self.FATIGUE_TIME = 3.0

        # Variables
        self.closed_start = None
        self.last_closed = None
        self.closure_duration = 0
        self.status = "AWAKE"

    # Calibration ke baad threshold update hogi
    def set_threshold(self, threshold):

        self.threshold = threshold

    def update(self, ear):

        current_time = time.time()

        # Eyes Closed
        if ear < self.threshold:

            if self.closed_start is None:
                self.closed_start = current_time

            self.last_closed = current_time

            self.closure_duration = current_time - self.closed_start

        # Eyes Open
        else:

            # MediaPipe agar 1-2 frames miss kare to timer reset na ho
            if (
                self.last_closed is not None
                and current_time - self.last_closed < self.GRACE_PERIOD
            ):
                pass

            else:
                self.closed_start = None
                self.last_closed = None
                self.closure_duration = 0

        # Decide Status
        if self.closure_duration >= self.FATIGUE_TIME:

            self.status = "FATIGUED"

        elif self.closure_duration >= self.DROWSY_TIME:

            self.status = "DROWSY"

        else:

            self.status = "AWAKE"

        return {

            "duration": self.closure_duration,

            "status": self.status

        }
    def reset(self):

        self.closed_start = None
        self.last_closed = None
        self.closure_duration = 0
        self.status = "AWAKE"