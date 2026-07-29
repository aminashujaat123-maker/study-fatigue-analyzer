from utils.math_utils import MathUtils


class EARCalculator:

    LEFT_EYE = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE = [362, 385, 387, 263, 373, 380]

    def _get_eye_points(self, landmarks, eye_indices, width, height):

        points = []

        for idx in eye_indices:
            landmark = landmarks.landmark[idx]

            x = int(landmark.x * width)
            y = int(landmark.y * height)

            points.append((x, y))

        return points

    def calculate_ear(self, landmarks, width, height):

        left_eye = self._get_eye_points(
            landmarks,
            self.LEFT_EYE,
            width,
            height
        )

        right_eye = self._get_eye_points(
            landmarks,
            self.RIGHT_EYE,
            width,
            height
        )

        left_ear = self._calculate(left_eye)

        right_ear = self._calculate(right_eye)

        return (left_ear + right_ear) / 2

    def _calculate(self, eye):

        vertical1 = MathUtils.distance(eye[1], eye[5])

        vertical2 = MathUtils.distance(eye[2], eye[4])

        horizontal = MathUtils.distance(eye[0], eye[3])

        if horizontal == 0:
            return 0

        ear = (vertical1 + vertical2) / (2 * horizontal)

        return ear