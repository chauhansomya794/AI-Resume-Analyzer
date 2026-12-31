from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from io import BytesIO
from xml.sax.saxutils import escape


def create_resume_pdf(data):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ResumeTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=22
    )

    heading_style = ParagraphStyle(
        "ResumeHeading",
        parent=styles["Heading2"],
        textColor=colors.darkblue,
        fontSize=13
    )

    story = []

    story.append(
        Paragraph(escape(data["name"]), title_style)
    )

    story.append(
        Paragraph(
            escape(data["email"]) + " | " +
            escape(data["phone"]),
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 20))

    sections = [
        ("Career Objective", data["objective"]),
        ("Education", data["education"]),
        ("Technical Skills", data["skills"]),
        ("Projects", data["projects"]),
        ("Certifications", data["certifications"])
    ]

    for heading, content in sections:

        story.append(
            Paragraph(heading, heading_style)
        )

        story.append(
            HRFlowable(width="100%", color=colors.grey)
        )

        safe_content = escape(content).replace("\n", "<br/>")

        story.append(
            Paragraph(
                safe_content or "Not provided",
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 15))

    pdf.build(story)

    buffer.seek(0)

    return buffer.getvalue()