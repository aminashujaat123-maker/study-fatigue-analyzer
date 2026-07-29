import cv2

from ai.camera import Camera
from ai.face_detector import FaceDetector


# Initialize Camera
camera = Camera()

# Initialize Face Detector
face_detector = FaceDetector()


while True:

    # Get Frame
    frame = camera.get_frame()

    if frame is None:
        print("Camera not found.")
        break

    # Detect Faces
    results = face_detector.detect_faces(frame)

    # Draw Face Bounding Boxes
    frame = face_detector.draw_faces(frame, results)

    # Show Camera
    cv2.imshow("Study Fatigue Analyzer Camera", frame)

    key = cv2.waitKey(1)

    if key == ord("q"):
        break


camera.release()
cv2.destroyAllWindows()