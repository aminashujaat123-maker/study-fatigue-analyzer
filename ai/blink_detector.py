import time


class BlinkDetector:

    def __init__(self):

        # Default thresholds
        self.start_threshold = 0.20
        self.end_threshold = 0.24

        # Blink state
        self.blink_started = False

        self.blink_count = 0

        # Prevent double counting
        self.cooldown = 0.20
        self.last_blink_time = 0

    def set_threshold(self, threshold):

        self.start_threshold = threshold

        # Hysteresis
        self.end_threshold = threshold + 0.03

    def update(self, ear):

        current_time = time.time()

        blink_detected = False

        # ---------------- Blink Start ----------------

        if (
            not self.blink_started
            and ear < self.start_threshold
        ):

            self.blink_started = True

        # ---------------- Blink End ----------------

        elif (
            self.blink_started
            and ear > self.end_threshold
        ):

            if current_time - self.last_blink_time > self.cooldown:

                self.blink_count += 1
                self.last_blink_time = current_time
                blink_detected = True

            self.blink_started = False

        return {

            "blink_count": self.blink_count,

            "blink_detected": blink_detected

        }
    def reset(self):

        self.blink_started = False
        self.blink_count = 0
        self.last_blink_time = 0