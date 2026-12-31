
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from io import BytesIO

def create_template_resume(content, template="Professional"):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    if template == "Modern":
        heading_color = colors.HexColor("#2563eb")

    elif template == "ATS-Friendly":
        heading_color = colors.black

    else:
        heading_color = colors.HexColor("#172554")

    title_style = ParagraphStyle(
        "ResumeTitle",
        parent=styles["Title"],
        textColor=heading_color,
        fontSize=20,
        spaceAfter=15
    )

    normal_style = ParagraphStyle(
        "ResumeBody",
        parent=styles["Normal"],
        fontSize=10,
        leading=15,
        spaceAfter=8
    )

    story = []

    story.append(
        Paragraph("PROFESSIONAL RESUME", title_style)
    )

    story.append(Spacer(1, 15))

    for line in content.splitlines():

        line = line.strip()

        if not line:
            story.append(Spacer(1, 8))
            continue

        safe_line = (
            line.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
        )

        story.append(
            Paragraph(safe_line, normal_style)
        )

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()