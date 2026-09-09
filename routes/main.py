from flask import Blueprint, render_template, Response, redirect, url_for, request, flash, send_file, jsonify
from flask_login import login_required, current_user

from camera import generate_frames, stop_monitoring_session
import camera

from models.monitoring import MonitoringSession
from models.user import User
from datetime import datetime
from utils.pdf_generator import generate_pdf
from datetime import timezone
from sqlalchemy import func
from extensions import db, bcrypt
import csv
import io

main = Blueprint("main", __name__)



# =====================================
# Dashboard
# =====================================

@main.route("/dashboard")
@login_required
def dashboard():

    latest_session = (
        MonitoringSession.query
        .filter_by(user_id=current_user.id)
        .order_by(MonitoringSession.start_time.desc())
        .first()
    )

    if latest_session:

        latest_fatigue_score = latest_session.fatigue_score

        seconds = int(latest_session.duration or 0)
        minutes = seconds // 60
        remaining_seconds = seconds % 60

        latest_duration_text = f"{minutes:02d}:{remaining_seconds:02d}"

    else:

        latest_fatigue_score = 0
        latest_duration_text = "00:00"

    monitoring_status_text = (
        "Monitoring..." if camera.monitoring_active else "Ready"
    )

    # ==========================
    # Recent Activity (last 5 sessions)
    # ==========================

    recent_sessions = (
        MonitoringSession.query
        .filter_by(user_id=current_user.id)
        .order_by(MonitoringSession.start_time.desc())
        .limit(5)
        .all()
    )

    recent_activity = []

    for session in recent_sessions:

        session_date = (
            session.start_time
            .replace(tzinfo=timezone.utc)
            .astimezone()
            .strftime("%d %b")
        )

        session_seconds = int(session.duration or 0)
        session_minutes = session_seconds // 60
        session_remaining = session_seconds % 60

        if session_minutes > 0:
            duration_label = f"{session_minutes} min {session_remaining} sec"
        else:
            duration_label = f"{session_remaining} sec"

        recent_activity.append({
            "date": session_date,
            "fatigue_score": session.fatigue_score,
            "duration": duration_label,
        })

    return render_template(
        "dashboard.html",
        user=current_user,
        latest_fatigue_score=latest_fatigue_score,
        latest_duration_text=latest_duration_text,
        monitoring_status_text=monitoring_status_text,
        recent_activity=recent_activity,
    )


# =====================================
# Monitoring
# =====================================

@main.route("/monitoring")
@login_required
def monitoring():

    return render_template("monitoring.html")


# =====================================
# Monitoring Status (JSON, used for live alerts)
# =====================================

@main.route("/monitoring/status")
@login_required
def monitoring_status():

    return jsonify({
        "monitoring_active": camera.monitoring_active,
        "calibration_finished": camera.calibration_finished,
        "remaining_time": camera.remaining_time,
        "ear": round(camera.ear, 2),
        "mar": round(camera.mar, 2),
        "eye_status": camera.eye_status,
        "closure_time": round(camera.closure_time, 1),
        "mouth_time": round(camera.mouth_time, 1),
        "blink_count": camera.blink_count,
        "yawn_count": camera.yawn_count,
        "fatigue_score": camera.fatigue_score,
        "fatigue_level": camera.fatigue_level,
        "recommendation": camera.recommendation,
    })


# =====================================
# History
# =====================================

@main.route("/history")
@login_required
def history():

    sessions = (
        MonitoringSession.query
        .filter_by(user_id=current_user.id)
        .order_by(MonitoringSession.start_time.desc())
        .all()
    )

    return render_template(
        "history.html",
        sessions=sessions
    )


# =====================================
# Analytics
# =====================================

@main.route("/analytics")
@login_required
def analytics():

    sessions = (
        MonitoringSession.query
        .filter_by(user_id=current_user.id)
        .order_by(MonitoringSession.start_time.asc())
        .all()
    )

    labels = []
    fatigue_scores = []
    blink_counts = []
    yawn_counts = []

    for session in sessions:

        local_dt = (
            session.start_time
            .replace(tzinfo=timezone.utc)
            .astimezone()
        )

        labels.append(local_dt.strftime("%d %b, %I:%M %p"))
        fatigue_scores.append(session.fatigue_score)
        blink_counts.append(session.blink_count)
        yawn_counts.append(session.yawn_count)

    # ==========================
    # Quick Summary Stats
    # ==========================

    total_sessions = len(sessions)

    if total_sessions > 0:

        avg_fatigue = round(sum(fatigue_scores) / total_sessions)

        best_session_score = min(fatigue_scores)

        worst_session_score = max(fatigue_scores)

    else:

        avg_fatigue = 0
        best_session_score = 0
        worst_session_score = 0

    return render_template(

        "analytics.html",

        has_data=total_sessions > 0,

        labels=labels,
        fatigue_scores=fatigue_scores,
        blink_counts=blink_counts,
        yawn_counts=yawn_counts,

        total_sessions=total_sessions,
        avg_fatigue=avg_fatigue,
        best_session_score=best_session_score,
        worst_session_score=worst_session_score,

    )


# =====================================
# Daily Totals (used for Study Streak)
# =====================================

@main.route("/api/daily_totals")
@login_required
def daily_totals():

    sessions = (
        MonitoringSession.query
        .filter_by(user_id=current_user.id)
        .all()
    )

    totals = {}

    for session in sessions:

        local_date = (
            session.start_time
            .replace(tzinfo=timezone.utc)
            .astimezone()
            .date()
        )

        date_str = local_date.isoformat()

        totals[date_str] = totals.get(date_str, 0) + (session.duration or 0)

    result = [
        {"date": d, "total_seconds": round(t)}
        for d, t in totals.items()
    ]

    return jsonify(result)


# =====================================
# Session Comparison
# =====================================

@main.route("/compare")
@login_required
def compare():

    all_sessions = (
        MonitoringSession.query
        .filter_by(user_id=current_user.id)
        .order_by(MonitoringSession.start_time.desc())
        .all()
    )

    session_options = []

    for session in all_sessions:

        local_dt = (
            session.start_time
            .replace(tzinfo=timezone.utc)
            .astimezone()
        )

        session_options.append({
            "id": session.id,
            "label": local_dt.strftime("%d %b %Y, %I:%M %p") + f" (ID {session.id})",
        })

    session_a_id = request.args.get("session_a", type=int)
    session_b_id = request.args.get("session_b", type=int)

    session_a = None
    session_b = None

    if session_a_id:
        session_a = MonitoringSession.query.filter_by(
            id=session_a_id, user_id=current_user.id
        ).first()

    if session_b_id:
        session_b = MonitoringSession.query.filter_by(
            id=session_b_id, user_id=current_user.id
        ).first()

    def format_session(session):

        if not session:
            return None

        local_dt = (
            session.start_time
            .replace(tzinfo=timezone.utc)
            .astimezone()
        )

        seconds = int(session.duration or 0)
        minutes = seconds // 60
        remaining_seconds = seconds % 60

        return {
            "id": session.id,
            "date": local_dt.strftime("%d %b %Y, %I:%M %p"),
            "duration": f"{minutes}m {remaining_seconds}s",
            "blink_count": session.blink_count,
            "yawn_count": session.yawn_count,
            "avg_ear": round(session.avg_ear or 0, 3),
            "avg_mar": round(session.avg_mar or 0, 3),
            "fatigue_score": session.fatigue_score,
            "fatigue_level": session.fatigue_level,
            "recommendation": session.recommendation,
        }

    return render_template(

        "compare.html",

        session_options=session_options,

        session_a_id=session_a_id,
        session_b_id=session_b_id,

        session_a=format_session(session_a),
        session_b=format_session(session_b),

    )


# =====================================
# Pomodoro Timer
# =====================================

@main.route("/pomodoro")
@login_required
def pomodoro():

    return render_template("pomodoro.html")


# =====================================
# Report
# =====================================

@main.route("/report")
@login_required
def report():

    latest_session = (
        MonitoringSession.query
        .filter_by(user_id=current_user.id)
        .order_by(MonitoringSession.start_time.desc())
        .first()
    )

    overall_result = "Excellent"
    overall_color = "#22c55e"
    insights = []

    start_time = "N/A"
    end_time = "N/A"
    duration_text = "0 sec"
    generated_time = "N/A"

    if latest_session:

        # ==========================
        # AI Insights
        # ==========================

        if latest_session.blink_count < 10:
            insights.append("Normal blink rate detected.")
        else:
            insights.append("Frequent blinking detected.")

        if latest_session.yawn_count == 0:
            insights.append("No yawning detected during the session.")
        elif latest_session.yawn_count <= 2:
            insights.append("Occasional yawning observed.")
        else:
            insights.append("Frequent yawning detected.")

        if latest_session.fatigue_score < 30:
            insights.append(
                "Low fatigue level. Good concentration maintained."
            )
        elif latest_session.fatigue_score < 60:
            insights.append(
                "Moderate fatigue detected. Consider taking a short break."
            )
        else:
            insights.append(
                "High fatigue detected. Rest is strongly recommended."
            )

        # ==========================
        # Overall Result
        # ==========================

        if latest_session.fatigue_score < 30:

            overall_result = "Excellent"
            overall_color = "#22c55e"

        elif latest_session.fatigue_score < 60:

            overall_result = "Moderate"
            overall_color = "#f59e0b"

        else:

            overall_result = "Needs Rest"
            overall_color = "#ef4444"

        # ==========================
        # Date & Time
        # ==========================

        start_time = (
            latest_session.start_time
            .replace(tzinfo=timezone.utc)
            .astimezone()
            .strftime("%d %b %Y, %I:%M %p")
        )

        end_time = (
            latest_session.end_time
            .replace(tzinfo=timezone.utc)
            .astimezone()
            .strftime("%d %b %Y, %I:%M %p")
            if latest_session.end_time
            else "N/A"
        )

        seconds = int(latest_session.duration)

        minutes = seconds // 60

        remaining_seconds = seconds % 60

        if minutes > 0:

            duration_text = (
                f"{minutes} min {remaining_seconds} sec"
            )

        else:

            duration_text = (
                f"{remaining_seconds} sec"
            )

        # ==========================
        # Generated Time
        # ==========================

        generated_time = (
            latest_session.created_at
            .replace(tzinfo=timezone.utc)
            .astimezone()
            .strftime("%d %b %Y, %I:%M %p")
        )

    return render_template(

        "report.html",

        report=latest_session,

        insights=insights,

        overall_result=overall_result,

        overall_color=overall_color,

        start_time=start_time,

        end_time=end_time,

        duration_text=duration_text,

        generated_time=generated_time

    )


# =====================================
# Download Report as PDF
# =====================================

@main.route("/report/download")
@login_required
def download_report():

    latest_session = (
        MonitoringSession.query
        .filter_by(user_id=current_user.id)
        .order_by(MonitoringSession.start_time.desc())
        .first()
    )

    if not latest_session:
        return redirect(url_for("main.report"))

    return generate_pdf(latest_session, current_user)


# =====================================
# Profile
# =====================================

@main.route("/profile")
@login_required
def profile():

    # ==========================
    # Aggregate Stats
    # ==========================

    stats = (
        db.session.query(
            func.count(MonitoringSession.id),
            func.sum(MonitoringSession.duration),
            func.avg(MonitoringSession.fatigue_score),
            func.max(MonitoringSession.fatigue_score),
            func.min(MonitoringSession.fatigue_score),
            func.sum(MonitoringSession.blink_count),
            func.sum(MonitoringSession.yawn_count),
        )
        .filter_by(user_id=current_user.id)
        .first()
    )

    (
        total_sessions,
        total_duration,
        avg_fatigue,
        max_fatigue,
        min_fatigue,
        total_blinks,
        total_yawns,
    ) = stats

    total_sessions = total_sessions or 0
    total_duration = total_duration or 0
    avg_fatigue = round(avg_fatigue) if avg_fatigue else 0
    max_fatigue = max_fatigue or 0
    min_fatigue = min_fatigue or 0
    total_blinks = total_blinks or 0
    total_yawns = total_yawns or 0

    # ==========================
    # Total Study Time (formatted)
    # ==========================

    total_seconds = int(total_duration)

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60

    if hours > 0:
        total_time_text = f"{hours} hr {minutes} min"
    elif minutes > 0:
        total_time_text = f"{minutes} min {seconds} sec"
    else:
        total_time_text = f"{seconds} sec"

    # ==========================
    # AI Performance Summary
    # ==========================

    if total_sessions == 0:

        performance_label = "No Data Yet"
        performance_note = "Complete a monitoring session to see your AI performance summary."

    elif avg_fatigue < 30:

        performance_label = "Excellent Student"
        performance_note = "Keep maintaining your healthy study habits."

    elif avg_fatigue < 60:

        performance_label = "Good Student"
        performance_note = "Try to take short breaks during long study sessions."

    else:

        performance_label = "Needs Improvement"
        performance_note = "Consider more frequent breaks and better rest."

    # ==========================
    # Recent Activity (last 5 sessions)
    # ==========================

    recent_sessions = (
        MonitoringSession.query
        .filter_by(user_id=current_user.id)
        .order_by(MonitoringSession.start_time.desc())
        .limit(5)
        .all()
    )

    recent_activity = []

    for session in recent_sessions:

        session_date = (
            session.start_time
            .replace(tzinfo=timezone.utc)
            .astimezone()
            .strftime("%d %b")
        )

        session_seconds = int(session.duration)
        session_minutes = session_seconds // 60
        session_remaining = session_seconds % 60

        if session_minutes > 0:
            duration_label = f"{session_minutes} min {session_remaining} sec"
        else:
            duration_label = f"{session_remaining} sec"

        recent_activity.append({
            "date": session_date,
            "fatigue_score": session.fatigue_score,
            "duration": duration_label,
        })

    # ==========================
    # Achievement Badges
    # ==========================

    badges = []

    if total_sessions >= 1:
        badges.append({"icon": "🏅", "label": "First Session Completed"})

    if total_sessions >= 10:
        badges.append({"icon": "🥈", "label": "10 Sessions Completed"})

    if total_seconds >= 50 * 60:
        badges.append({"icon": "🥇", "label": "50 Minutes Studied"})

    if total_sessions >= 5:
        badges.append({"icon": "🔥", "label": "Consistent Learner"})

    # ==========================
    # Account Created Date
    # ==========================

    account_created = (
        current_user.created_at
        .replace(tzinfo=timezone.utc)
        .astimezone()
        .strftime("%d %b %Y")
    )

    return render_template(

        "profile.html",

        total_sessions=total_sessions,
        total_time_text=total_time_text,
        avg_fatigue=avg_fatigue,
        max_fatigue=max_fatigue,
        min_fatigue=min_fatigue,
        total_blinks=total_blinks,
        total_yawns=total_yawns,

        performance_label=performance_label,
        performance_note=performance_note,

        recent_activity=recent_activity,

        badges=badges,

        account_created=account_created,

    )


# =====================================
# Settings
# =====================================

@main.route("/settings", methods=["GET", "POST"])
@login_required
def settings():

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()

        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirm_new_password = request.form.get("confirm_new_password", "")

        # ==========================
        # Basic Validation
        # ==========================

        if not full_name or not email:
            flash("Name and email cannot be empty.", "warning")
            return redirect(url_for("main.settings"))

        # ==========================
        # Email Uniqueness Check
        # ==========================

        existing_user = User.query.filter(
            User.email == email,
            User.id != current_user.id
        ).first()

        if existing_user:
            flash("That email is already used by another account.", "warning")
            return redirect(url_for("main.settings"))

        current_user.full_name = full_name
        current_user.email = email

        # ==========================
        # Password Change (Optional)
        # ==========================

        if current_password or new_password or confirm_new_password:

            if not current_password or not new_password or not confirm_new_password:
                flash("Please fill all three password fields to change your password.", "warning")
                return redirect(url_for("main.settings"))

            if not bcrypt.check_password_hash(current_user.password, current_password):
                flash("Current password is incorrect.", "danger")
                return redirect(url_for("main.settings"))

            if new_password != confirm_new_password:
                flash("New passwords do not match.", "danger")
                return redirect(url_for("main.settings"))

            if len(new_password) < 6:
                flash("New password must be at least 6 characters.", "warning")
                return redirect(url_for("main.settings"))

            current_user.password = bcrypt.generate_password_hash(
                new_password
            ).decode("utf-8")

        db.session.commit()

        flash("Settings updated successfully.", "success")

        return redirect(url_for("main.settings"))

    return render_template("settings.html")


# =====================================
# Data Management: Delete History
# =====================================

@main.route("/settings/delete_history", methods=["POST"])
@login_required
def delete_history():

    MonitoringSession.query.filter_by(
        user_id=current_user.id
    ).delete()

    db.session.commit()

    flash("Your monitoring history has been deleted.", "success")

    return redirect(url_for("main.settings"))


# =====================================
# Data Management: Download All Reports (CSV)
# =====================================

@main.route("/settings/download_all")
@login_required
def download_all_reports():

    sessions = (
        MonitoringSession.query
        .filter_by(user_id=current_user.id)
        .order_by(MonitoringSession.start_time.desc())
        .all()
    )

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "Start Time",
        "End Time",
        "Duration (s)",
        "Blink Count",
        "Yawn Count",
        "Avg EAR",
        "Avg MAR",
        "Fatigue Score",
        "Fatigue Level",
        "Recommendation",
    ])

    for session in sessions:

        writer.writerow([
            session.id,
            session.start_time.replace(tzinfo=timezone.utc).astimezone().strftime("%d-%m-%Y %I:%M %p"),
            session.end_time.replace(tzinfo=timezone.utc).astimezone().strftime("%d-%m-%Y %I:%M %p") if session.end_time else "",
            f"{session.duration:.1f}" if session.duration else "0",
            session.blink_count,
            session.yawn_count,
            f"{session.avg_ear:.3f}" if session.avg_ear else "0",
            f"{session.avg_mar:.3f}" if session.avg_mar else "0",
            session.fatigue_score,
            session.fatigue_level,
            session.recommendation,
        ])

    csv_data = output.getvalue()
    output.close()

    buffer = io.BytesIO()
    buffer.write(csv_data.encode("utf-8"))
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="all_monitoring_reports.csv",
        mimetype="text/csv"
    )


# =====================================
# Video Feed
# =====================================

@main.route("/video_feed")
@login_required
def video_feed():

    return Response(
        generate_frames(current_user.id),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


# =====================================
# Stop Monitoring
# =====================================

@main.route("/stop_monitoring")
@login_required
def stop_monitoring():

    stop_monitoring_session()

    return redirect(
        url_for("main.history")
    )