from utils.math_utils import MathUtils


class MARCalculator:

    # MediaPipe Mouth Landmarks
    TOP = 13
    BOTTOM = 14

    LEFT = 78
    RIGHT = 308

    def calculate_mar(self, face_landmarks, width, height):

        top = face_landmarks.landmark[self.TOP]
        bottom = face_landmarks.landmark[self.BOTTOM]
        left = face_landmarks.landmark[self.LEFT]
        right = face_landmarks.landmark[self.RIGHT]

        top = (top.x * width, top.y * height)
        bottom = (bottom.x * width, bottom.y * height)
        left = (left.x * width, left.y * height)
        right = (right.x * width, right.y * height)

        vertical = MathUtils.distance(top, bottom)

        horizontal = MathUtils.distance(left, right)

        if horizontal == 0:
            return 0

        mar = vertical / horizontal

        return mar