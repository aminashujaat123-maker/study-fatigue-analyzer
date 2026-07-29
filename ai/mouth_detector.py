import cv2


class MouthDetector:

    # Upper & Lower Lip Landmarks
    MOUTH_POINTS = [
        13, 14,
        78, 308,
        82, 312,
        87, 317
    ]

    def draw_mouth(self, frame, results):

        if not results.multi_face_landmarks:
            return frame

        h, w, _ = frame.shape

        for face_landmarks in results.multi_face_landmarks:

            for point in self.MOUTH_POINTS:

                landmark = face_landmarks.landmark[point]

                x = int(landmark.x * w)
                y = int(landmark.y * h)

                cv2.circle(
                    frame,
                    (x, y),
                    2,
                    (0, 255, 255),
                    -1
                )

        return frame