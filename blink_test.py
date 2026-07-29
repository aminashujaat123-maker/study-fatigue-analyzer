import cv2

from ai.camera import Camera
from ai.face_mesh import FaceMeshDetector
from ai.eye_detector import EyeDetector
from ai.ear_calculator import EARCalculator
from ai.blink_detector import BlinkDetector


# Initialize Components
camera = Camera()
face_mesh = FaceMeshDetector()
eye_detector = EyeDetector()
ear_calculator = EARCalculator()
blink_detector = BlinkDetector()


while True:

    frame = camera.get_frame()

    if frame is None:
        print("Camera not found.")
        break

    # Process Face Mesh
    results = face_mesh.process(frame)

    # Draw Eye Landmarks
    frame = eye_detector.draw_eyes(frame, results)

    if results.multi_face_landmarks:

        h, w, _ = frame.shape

        for face_landmarks in results.multi_face_landmarks:

            # Calculate EAR
            ear = ear_calculator.calculate_ear(
                face_landmarks,
                w,
                h
            )

            # Update Blink Counter
            blink_count = blink_detector.update(ear)

            # Display EAR
            cv2.putText(
                frame,
                f"EAR : {ear:.2f}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            # Display Blink Count
            cv2.putText(
                frame,
                f"Blinks : {blink_count}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

    cv2.imshow("Study Fatigue Analyzer - Blink Detection", frame)

    key = cv2.waitKey(1)

    if key == ord("q"):
        break


camera.release()
cv2.destroyAllWindows()