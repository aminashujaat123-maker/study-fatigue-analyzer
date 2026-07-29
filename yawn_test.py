import cv2

from ai.camera import Camera
from ai.face_mesh import FaceMeshDetector
from ai.mouth_detector import MouthDetector
from ai.yawn_analyzer import YawnAnalyzer


camera = Camera()
face_mesh = FaceMeshDetector()
mouth_detector = MouthDetector()
yawn_analyzer = YawnAnalyzer()


while True:

    frame = camera.get_frame()

    if frame is None:
        break

    results = face_mesh.process(frame)

    frame = mouth_detector.draw_mouth(frame, results)

    if results.multi_face_landmarks:

        h, w, _ = frame.shape

        for face_landmarks in results.multi_face_landmarks:

            result = yawn_analyzer.analyze(
                face_landmarks,
                w,
                h
            )

            cv2.putText(
                frame,
                f"MAR : {result['mar']:.2f}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2,
            )

            cv2.putText(
                frame,
                f"Yawns : {result['yawn_count']}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2,
            )

            if result["mouth_open"]:

                cv2.putText(
                    frame,
                    f"Open : {result['mouth_duration']:.2f}s",
                    (20, 120),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 255),
                    2,
                )

    cv2.imshow("Yawn Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()