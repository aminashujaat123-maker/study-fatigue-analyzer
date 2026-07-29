from io import BytesIO

from flask import send_file

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate
from reportlab.platypus import Paragraph
from reportlab.platypus import Spacer


def generate_pdf(session, user):

    buffer = BytesIO()

    document = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    story = []

    # =====================================
    # Title
    # =====================================

    story.append(
        Paragraph(
            "Study Fatigue Analyzer Report",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 20))

    # =====================================
    # User Information
    # =====================================

    story.append(
        Paragraph(
            f"<b>Name:</b> {user.full_name}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Email:</b> {user.email}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 15))

    # =====================================
    # Session Information
    # =====================================

    story.append(
        Paragraph(
            "<b>Monitoring Summary</b>",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            f"Blink Count: {session.blink_count}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Yawn Count: {session.yawn_count}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Average EAR: {session.avg_ear:.3f}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Average MAR: {session.avg_mar:.3f}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Fatigue Score: {session.fatigue_score}%",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Fatigue Level: {session.fatigue_level}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Recommendation: {session.recommendation}",
            styles["Normal"]
        )
    )

    document.build(story)

    buffer.seek(0)

    return send_file(

        buffer,

        as_attachment=True,

        download_name="Study_Fatigue_Report.pdf",

        mimetype="application/pdf"

    )