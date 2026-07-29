import cv2

from ai.camera import Camera
from ai.face_mesh import FaceMeshDetector


# Initialize Camera
camera = Camera()

# Initialize Face Mesh Detector
face_mesh = FaceMeshDetector()


while True:

    # Get Camera Frame
    frame = camera.get_frame()

    if frame is None:
        print("Camera not found.")
        break

    # Process Face Mesh
    results = face_mesh.process(frame)

    # Draw 468 Face Landmarks
    frame = face_mesh.draw_landmarks(frame, results)

    # Show Output
    cv2.imshow("Study Fatigue Analyzer - Face Mesh", frame)

    key = cv2.waitKey(1)

    if key == ord("q"):
        break


camera.release()

cv2.destroyAllWindows()