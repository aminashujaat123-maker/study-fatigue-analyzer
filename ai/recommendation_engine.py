class RecommendationEngine:

    def get_recommendation(
        self,
        status,
        blink_count,
        yawn_count,
        closure_duration
    ):

        score = 0

        # =====================================
        # Eye Status
        # =====================================

        if status == "AWAKE":
            score += 10

        elif status == "DROWSY":
            score += 45

        elif status == "FATIGUED":
            score += 75

        # =====================================
        # Eye Closure
        # =====================================

        if closure_duration >= 3:
            score += 20

        elif closure_duration >= 1.5:
            score += 10

        # =====================================
        # Yawning
        # =====================================

        if yawn_count >= 5:
            score += 20

        elif yawn_count >= 3:
            score += 10

        # =====================================
        # Blink Count
        # (Temporary Logic)
        # =====================================

        if blink_count >= 30:
            score += 10

        # Maximum Score = 100
        score = min(score, 100)

        # =====================================
        # Recommendation
        # =====================================

        if score < 30:

            recommendation = "Continue Studying"

            level = "LOW"

        elif score < 60:

            recommendation = "Drink Water"

            level = "MEDIUM"

        elif score < 80:

            recommendation = "Take a Short Break"

            level = "HIGH"

        else:

            recommendation = "Stop Studying and Rest"

            level = "CRITICAL"

        return {

            "fatigue_score": score,

            "fatigue_level": level,

            "recommendation": recommendation

        }