from ai.mar_calculator import MARCalculator
from ai.yawn_detector import YawnDetector


class YawnAnalyzer:

    def __init__(self):

        self.mar_calculator = MARCalculator()
        self.yawn_detector = YawnDetector()

    def analyze(self, face_landmarks, width, height):

        mar = self.mar_calculator.calculate_mar(
            face_landmarks,
            width,
            height
        )

        result = self.yawn_detector.update(mar)

        return {

            "mar": mar,

            "yawn_count": result["yawn_count"],

            "mouth_open": result["mouth_open"],

            "mouth_duration": result["duration"]

        }