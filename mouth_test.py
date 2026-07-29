import cv2

from ai.camera import Camera
from ai.face_mesh import FaceMeshDetector
from ai.mouth_detector import MouthDetector


camera = Camera()
face_mesh = FaceMeshDetector()
mouth_detector = MouthDetector()

while True:

    frame = camera.get_frame()

    if frame is None:
        break

    results = face_mesh.process(frame)

    frame = mouth_detector.draw_mouth(frame, results)

    cv2.imshow("Mouth Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()