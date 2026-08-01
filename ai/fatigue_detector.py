from ai.ear_calculator import EARCalculator
from ai.blink_detector import BlinkDetector
from ai.eye_closure_detector import EyeClosureDetector

from ai.mar_calculator import MARCalculator
from ai.yawn_detector import YawnDetector

from ai.recommendation_engine import RecommendationEngine


class FatigueDetector:

    def __init__(self):

        # ==========================
        # AI Modules
        # ==========================

        self.ear_calculator = EARCalculator()

        self.blink_detector = BlinkDetector()

        self.eye_closure_detector = EyeClosureDetector()

        self.mar_calculator = MARCalculator()

        self.yawn_detector = YawnDetector()

        self.recommendation_engine = RecommendationEngine()

    def analyze(
        self,
        face_landmarks,
        width,
        height
    ):

        # =====================================
        # EAR
        # =====================================

        ear = self.ear_calculator.calculate_ear(
            face_landmarks,
            width,
            height
        )

        blink_result = self.blink_detector.update(ear)

        eye_result = self.eye_closure_detector.update(ear)

        # =====================================
        # MAR
        # =====================================

        mar = self.mar_calculator.calculate_mar(
            face_landmarks,
            width,
            height
        )

        yawn_result = self.yawn_detector.update(mar)

        # =====================================
        # Recommendation
        # =====================================

        recommendation = self.recommendation_engine.get_recommendation(

            eye_result["status"],

            blink_result["blink_count"],

            yawn_result["yawn_count"],

            eye_result["duration"]

        )

        fatigue_score = recommendation["fatigue_score"]

        # =====================================
        # Fatigue Level
        # =====================================

        if fatigue_score < 30:

            fatigue_level = "LOW"

        elif fatigue_score < 60:

            fatigue_level = "MEDIUM"

        elif fatigue_score < 80:

            fatigue_level = "HIGH"

        else:

            fatigue_level = "CRITICAL"

        # =====================================
        # Return Results
        # =====================================

        return {

            # Eye Information
            "ear": ear,

            "blink_count": blink_result["blink_count"],

            "status": eye_result["status"],

            "closure_duration": eye_result["duration"],

            # Mouth Information
            "mar": mar,

            "yawn_count": yawn_result["yawn_count"],

            "mouth_open": yawn_result["mouth_open"],

            "mouth_duration": yawn_result["duration"],

            # Fatigue Analysis
            "fatigue_score": fatigue_score,

            "fatigue_level": fatigue_level,

            "recommendation": recommendation["recommendation"]

        }
    def reset(self):

        self.blink_detector.reset()
        self.eye_closure_detector.reset()
        self.yawn_detector.reset()