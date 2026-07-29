import cv2
import mediapipe as mp


class FaceDetector:

    def __init__(self,
                 min_detection_confidence=0.5,
                 model_selection=0):

        self.mp_face_detection = mp.solutions.face_detection

        self.face_detector = self.mp_face_detection.FaceDetection(
            model_selection=model_selection,
            min_detection_confidence=min_detection_confidence
        )

        self.mp_drawing = mp.solutions.drawing_utils

    def detect_faces(self, frame):

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = self.face_detector.process(rgb_frame)

        return results

    def draw_faces(self, frame, results):

        if results.detections:

            height, width, _ = frame.shape

            for detection in results.detections:

                bbox = detection.location_data.relative_bounding_box

                x = int(bbox.xmin * width)
                y = int(bbox.ymin * height)
                w = int(bbox.width * width)
                h = int(bbox.height * height)

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                confidence = int(detection.score[0] * 100)

                cv2.putText(
                    frame,
                    f"Face {confidence}%",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

        return frame