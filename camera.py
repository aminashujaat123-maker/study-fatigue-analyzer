import cv2
import mediapipe as mp

from ai.eye_detector import EyeDetector
from ai.mouth_detector import MouthDetector

from ai.fatigue_detector import FatigueDetector
from ai.calibration import Calibration

from utils.session_manager import SessionManager


# =====================================
# Camera
# =====================================


# =====================================
# Monitoring Control
# =====================================

monitoring_active = False

# ===== NEW: shared state, updated live during monitoring =====
ear_history = []
mar_history = []
blink_count = 0
yawn_count = 0
fatigue_score = 0
fatigue_level = "LOW"
recommendation = "Continue Studying"


def stop_monitoring_session():
    """
    Called directly from the /stop_monitoring route.
    Stops the frame loop AND immediately saves the session,
    instead of waiting for the generator to notice and exit.
    """

    global monitoring_active

    monitoring_active = False

    finalize_session()


def finalize_session():
    """
    Computes averages from the live history and saves the
    session to the database. Runs inside the Flask request
    context (called from the route), so db.session works fine.
    """

    global ear_history, mar_history
    global blink_count, yawn_count
    global fatigue_score, fatigue_level, recommendation

    avg_ear = (
        sum(ear_history) / len(ear_history)
        if len(ear_history) > 0
        else 0
    )

    avg_mar = (
        sum(mar_history) / len(mar_history)
        if len(mar_history) > 0
        else 0
    )

    print("=" * 50)
    print("SAVING SESSION TO DATABASE")
    print("=" * 50)

    session_manager.stop(
        blink_count=blink_count,
        yawn_count=yawn_count,
        avg_ear=avg_ear,
        avg_mar=avg_mar,
        fatigue_score=fatigue_score,
        fatigue_level=fatigue_level,
        recommendation=recommendation
    )

    print("=" * 50)
    print("SESSION SAVED SUCCESSFULLY")
    print("=" * 50)

    # Reset history so the next session starts clean
    ear_history = []
    mar_history = []
    blink_count = 0
    yawn_count = 0
    fatigue_score = 0
    fatigue_level = "LOW"
    recommendation = "Continue Studying"


# =====================================
# MediaPipe Face Mesh
# =====================================

mp_face_mesh = mp.solutions.face_mesh

face_mesh = mp_face_mesh.FaceMesh(

    max_num_faces=1,

    refine_landmarks=True,

    min_detection_confidence=0.5,

    min_tracking_confidence=0.5

)

mp_draw = mp.solutions.drawing_utils

drawing_spec = mp_draw.DrawingSpec(

    thickness=1,

    circle_radius=1

)


# =====================================
# AI Objects
# =====================================

eye_detector = EyeDetector()

mouth_detector = MouthDetector()

fatigue_detector = FatigueDetector()

calibration = Calibration()

session_manager = SessionManager()


# =====================================
# Generate Frames
# =====================================

def generate_frames(user_id):

    global monitoring_active
    global ear_history, mar_history
    global blink_count, yawn_count
    global fatigue_score, fatigue_level, recommendation

    camera = cv2.VideoCapture(0)
    monitoring_active = True

    calibration.reset()

    fatigue_detector.reset()

    session_manager.start(user_id)

    ear_history = []

    mar_history = []

    blink_count = 0

    yawn_count = 0

    fatigue_score = 0

    fatigue_level = "LOW"

    recommendation = "Continue Studying"

    while monitoring_active:

        success, frame = camera.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        h, w, _ = frame.shape

        rgb = cv2.cvtColor(

            frame,

            cv2.COLOR_BGR2RGB

        )

        results = face_mesh.process(rgb)

        # =====================================
        # Default Values
        # =====================================

        ear = 0

        mar = 0

        eye_status = "AWAKE"

        closure_time = 0

        mouth_time = 0

        calibration_finished = calibration.finished

        remaining_time = 0

        # =====================================
        # Face Detected
        # =====================================

        if results.multi_face_landmarks:

            face_landmarks = results.multi_face_landmarks[0]

            mp_draw.draw_landmarks(

                image=frame,

                landmark_list=face_landmarks,

                connections=mp_face_mesh.FACEMESH_TESSELATION,

                landmark_drawing_spec=drawing_spec,

                connection_drawing_spec=drawing_spec

            )

            frame = eye_detector.draw_eyes(

                frame,

                results

            )

            frame = mouth_detector.draw_mouth(

                frame,

                results

            )

            # =====================================
            # Temporary EAR & MAR
            # =====================================

            ear = fatigue_detector.ear_calculator.calculate_ear(

                face_landmarks,

                w,

                h

            )

            mar = fatigue_detector.mar_calculator.calculate_mar(

                face_landmarks,

                w,

                h

            )

            # =====================================
            # Calibration
            # =====================================

            calibration_data = calibration.update(

                ear,

                mar

            )

            calibration_finished = calibration_data["finished"]

            remaining_time = calibration_data["remaining"]

            # =====================================
            # Calibration Complete
            # =====================================

            if calibration_finished:

                fatigue_detector.eye_closure_detector.set_threshold(

                    calibration_data["ear_threshold"]

                )

                fatigue_detector.blink_detector.set_threshold(

                    calibration_data["ear_threshold"]

                )

                fatigue_detector.yawn_detector.set_threshold(

                    calibration_data["mar_threshold"]

                )

                data = fatigue_detector.analyze(

                    face_landmarks,

                    w,

                    h

                )

                ear = data["ear"]

                mar = data["mar"]

                blink_count = data["blink_count"]

                yawn_count = data["yawn_count"]

                eye_status = data["status"]

                closure_time = data["closure_duration"]

                mouth_time = data["mouth_duration"]

                fatigue_score = data["fatigue_score"]

                fatigue_level = data["fatigue_level"]

                recommendation = data["recommendation"]

         # =====================================
         # Store Values for Database
         # =====================================

                ear_history.append(ear)

                mar_history.append(mar)

        # =====================================
        # Display Information
        # =====================================

        if not calibration_finished:

            cv2.putText(
                frame,
                "CALIBRATING...",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "Look Straight",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "Keep Eyes Open",
                (20, 115),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "Keep Mouth Closed",
                (20, 150),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Starting in : {remaining_time}",
                (20, 200),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

        else:

            cv2.putText(
                frame,
                f"EAR : {ear:.2f}",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"MAR : {mar:.2f}",
                (20, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (255, 0, 255),
                2
            )

            cv2.putText(
                frame,
                f"Blinks : {blink_count}",
                (20, 105),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (255, 0, 0),
                2
            )

            cv2.putText(
                frame,
                f"Yawns : {yawn_count}",
                (20, 140),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 200, 255),
                2
            )

            cv2.putText(
                frame,
                f"Status : {eye_status}",
                (20, 175),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Closed : {closure_time:.1f}s",
                (20, 210),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (255, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Mouth : {mouth_time:.1f}s",
                (20, 245),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (255, 255, 255),
                2
            )

            # =====================================
            # Fatigue Score Color
            # =====================================

            if fatigue_score < 30:

                score_color = (0, 255, 0)

            elif fatigue_score < 60:

                score_color = (0, 255, 255)

            else:

                score_color = (0, 0, 255)

            cv2.putText(
                frame,
                f"Fatigue : {fatigue_score}%",
                (20, 280),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                score_color,
                2
            )

            cv2.putText(
                frame,
                f"Level : {fatigue_level}",
                (20, 315),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                score_color,
                2
            )

            cv2.putText(
                frame,
                recommendation,
                (20, 350),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (255, 255, 255),
                2
            )

        # =====================================
        # Encode Frame
        # =====================================

        ret, buffer = cv2.imencode(
            ".jpg",
            frame
        )

        frame = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n'
            + frame +
            b'\r\n'
        )

    # =====================================
    # Monitoring Finished
    # (Session is now saved directly from
    #  stop_monitoring_session(), NOT here.
    #  This avoids waiting on the browser
    #  to close the stream before saving.)
    # =====================================

    # =====================================
    # Reset Calibration
    # =====================================

    calibration.reset()

    # =====================================
    # Release Camera
    # =====================================

    camera.release()