import cv2

from ai.camera import Camera
from ai.face_mesh import FaceMeshDetector
from ai.eye_detector import EyeDetector


# Initialize Camera
camera = Camera()

# Initialize Face Mesh
face_mesh = FaceMeshDetector()

# Initialize Eye Detector
eye_detector = EyeDetector()


while True:

    # Get Frame
    frame = camera.get_frame()

    if frame is None:
        print("Camera not found.")
        break

    # Process Face Mesh
    results = face_mesh.process(frame)

    # Draw Eye Landmarks
    frame = eye_detector.draw_eyes(frame, results)

    # Show Output
    cv2.imshow("Study Fatigue Analyzer - Eye Detection", frame)

    key = cv2.waitKey(1)

    if key == ord("q"):
        break


camera.release()
cv2.destroyAllWindows()