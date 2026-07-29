import cv2

from ai.camera import Camera
from ai.face_mesh import FaceMeshDetector
from ai.eye_detector import EyeDetector
from ai.fatigue_detector import FatigueDetector


camera = Camera()
face_mesh = FaceMeshDetector()
eye_detector = EyeDetector()
fatigue_detector = FatigueDetector()


while True:

    frame = camera.get_frame()

    if frame is None:
        break

    results = face_mesh.process(frame)

    frame = eye_detector.draw_eyes(frame, results)

    if results.multi_face_landmarks:

        h, w, _ = frame.shape

        for face_landmarks in results.multi_face_landmarks:

            result = fatigue_detector.analyze(
                face_landmarks,
                w,
                h
            )

            # ---------------- EAR ----------------

            cv2.putText(
                frame,
                f"EAR : {result['ear']:.2f}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            # ---------------- Blink Count ----------------

            cv2.putText(
                frame,
                f"Blinks : {result['blink_count']}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            # ---------------- Eye Closure ----------------

            cv2.putText(
                frame,
                f"Eyes Closed : {result['closure_duration']:.2f}s",
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            # ==================================================
            # CALIBRATION MODE
            # ==================================================

            if not result["calibrated"]:

                cv2.putText(
                    frame,
                    "CALIBRATING...",
                    (20, 170),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (255, 255, 0),
                    2,
                )

                cv2.putText(
                    frame,
                    "Keep Your Eyes Open",
                    (20, 205),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 0),
                    2,
                )

                cv2.putText(
                    frame,
                    f"Remaining : {result['remaining']} s",
                    (20, 240),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 0),
                    2,
                )

            # ==================================================
            # NORMAL DETECTION MODE
            # ==================================================

            else:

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
                    (20, 170),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    color,
                    2,
                )

                cv2.putText(
                    frame,
                    f"Threshold : {result['threshold']:.3f}",
                    (20, 205),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2,
                )

                if status == "FATIGUED":

                    cv2.putText(
                        frame,
                        "PLEASE TAKE A BREAK!",
                        (20, 245),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.9,
                        (0, 0, 255),
                        2,
                    )

    cv2.imshow("Study Fatigue Analyzer", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


camera.release()
cv2.destroyAllWindows()