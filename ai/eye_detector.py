import cv2
import math


class EyeDetector:

    LEFT_EYE = [33, 160, 158, 133, 153, 144]

    RIGHT_EYE = [362, 385, 387, 263, 373, 380]

    # =====================================
    # Draw Eye Landmarks
    # =====================================

    def draw_eyes(self, frame, results):

        if not results.multi_face_landmarks:
            return frame

        h, w, _ = frame.shape

        for face_landmarks in results.multi_face_landmarks:

            # Left Eye
            for idx in self.LEFT_EYE:

                point = face_landmarks.landmark[idx]

                x = int(point.x * w)
                y = int(point.y * h)

                cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)

            # Right Eye
            for idx in self.RIGHT_EYE:

                point = face_landmarks.landmark[idx]

                x = int(point.x * w)
                y = int(point.y * h)

                cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)

        return frame

    # =====================================
    # Distance Between Two Points
    # =====================================

    def distance(self, point1, point2):

        return math.sqrt(
            (point1.x - point2.x) ** 2 +
            (point1.y - point2.y) ** 2
        )

    # =====================================
    # Calculate EAR
    # =====================================

    def calculate_ear(self, landmarks, eye_points):

        p1 = landmarks[eye_points[0]]
        p2 = landmarks[eye_points[1]]
        p3 = landmarks[eye_points[2]]
        p4 = landmarks[eye_points[3]]
        p5 = landmarks[eye_points[4]]
        p6 = landmarks[eye_points[5]]

        vertical1 = self.distance(p2, p5)
        vertical2 = self.distance(p3, p6)

        horizontal = self.distance(p1, p4)

        if horizontal == 0:
            return 0

        ear = (vertical1 + vertical2) / (2 * horizontal)

        return ear

    # =====================================
    # Get Average EAR
    # =====================================

    def get_ear(self, results):

        if not results.multi_face_landmarks:
            return 0

        face = results.multi_face_landmarks[0]

        landmarks = face.landmark

        left_ear = self.calculate_ear(
            landmarks,
            self.LEFT_EYE
        )

        right_ear = self.calculate_ear(
            landmarks,
            self.RIGHT_EYE
        )

        return (left_ear + right_ear) / 2