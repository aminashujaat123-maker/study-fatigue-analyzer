import time


class YawnDetector:

    def __init__(self):

        self.threshold = 0.20

        self.minimum_duration = 1.0

        self.cooldown = 1.5

        self.yawn_started = False

        self.start_time = None

        self.last_yawn_time = 0

        self.yawn_count = 0

    def set_threshold(self, threshold):

        self.threshold = threshold

    def update(self, mar):

        current_time = time.time()

        yawn_detected = False

        # ==========================
        # Mouth Open
        # ==========================

        if not self.yawn_started:

            if mar > self.threshold:

                self.yawn_started = True
                self.start_time = current_time

        # ==========================
        # Mouth Already Open
        # ==========================

        else:

            if mar <= self.threshold:

                duration = current_time - self.start_time

                if (
                    duration >= self.minimum_duration
                    and current_time - self.last_yawn_time > self.cooldown
                ):

                    self.yawn_count += 1

                    self.last_yawn_time = current_time

                    yawn_detected = True

                self.yawn_started = False
                self.start_time = None

        # ==========================
        # Live Duration
        # ==========================

        if self.yawn_started:

            live_duration = current_time - self.start_time

        else:

            live_duration = 0

        return {

            "yawn_count": self.yawn_count,

            "mouth_open": self.yawn_started,

            "duration": live_duration,

            "yawn_detected": yawn_detected

        }
    def reset(self):

        self.yawn_started = False
        self.start_time = None
        self.last_yawn_time = 0
        self.yawn_count = 0