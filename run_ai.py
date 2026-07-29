import cv2

from ai.camera import Camera
from ai.face_mesh import FaceMeshDetector
from ai.eye_detector import EyeDetector
from ai.mouth_detector import MouthDetector
from ai.fatigue_detector import FatigueDetector


camera = Camera()
face_mesh = FaceMeshDetector()
eye_detector = EyeDetector()
mouth_detector = MouthDetector()
fatigue_detector = FatigueDetector()


while True:

    frame = camera.get_frame()

    if frame is None:
        break

    results = face_mesh.process(frame)

    frame = eye_detector.draw_eyes(frame, results)
    frame = mouth_detector.draw_mouth(frame, results)

    if results.multi_face_landmarks:

        h, w, _ = frame.shape

        for face_landmarks in results.multi_face_landmarks:

            result = fatigue_detector.analyze(
                face_landmarks,
                w,
                h
            )

            # ================= EAR =================

            cv2.putText(
                frame,
                f"EAR : {result['ear']:.2f}",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            # ================= MAR =================

            cv2.putText(
                frame,
                f"MAR : {result['mar']:.2f}",
                (20, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

            # ================= Blink =================

            cv2.putText(
                frame,
                f"Blinks : {result['blink_count']}",
                (20, 95),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            # ================= Yawn =================

            cv2.putText(
                frame,
                f"Yawns : {result['yawn_count']}",
                (20, 125),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            # ================= Eye Closure =================

            cv2.putText(
                frame,
                f"Eyes Closed : {result['closure_duration']:.2f}s",
                (20, 155),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            # ================= Status =================

            status = result["status"]

            if status == "AWAKE":
                color = (0, 255, 0)
            elif status == "DROWSY":
                color = (0, 255, 255)
            else:
                color = (0, 0, 255)

            cv2.putText(
                frame,
                f"Status : {status}",
                (20, 190),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2
            )

            # ================= Fatigue Score =================

            cv2.putText(
                frame,
                f"Fatigue Score : {result['fatigue_score']}%",
                (20, 225),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 200, 0),
                2
            )

            # ================= Recommendation =================

            cv2.putText(
                frame,
                f"Recommendation : {result['recommendation']}",
                (20, 260),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 0),
                2
            )

    cv2.imshow("Study Fatigue Analyzer", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


camera.release()
cv2.destroyAllWindows()