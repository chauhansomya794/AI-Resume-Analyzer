from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from io import BytesIO


def create_pdf_report(result):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph(
            "AI RESUME ANALYSIS REPORT",
            styles["Title"]
        )
    )

    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            f"Name: {result.get('name', 'Not provided')}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"Job Role: {result.get('job_role', 'Not provided')}",
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 20))

    data = [
        ["Resume Score", "ATS Score"],
        [
            str(result.get("resume_score", 0)),
            str(result.get("ats_score", 0))
        ]
    ]

    table = Table(data)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.blue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 10)
    ]))

    content.append(table)

    content.append(Spacer(1, 20))

    content.append(
        Paragraph("Summary", styles["Heading2"])
    )

    content.append(
        Paragraph(
            str(result.get("summary", "No summary available")),
            styles["Normal"]
        )
    )

    for title, key in [
        ("Strengths", "strengths"),
        ("Weaknesses", "weaknesses"),
        ("Suggestions", "suggestions"),
        ("Matched Keywords", "matched_keywords"),
        ("Missing Keywords", "missing_keywords")
    ]:

        content.append(Spacer(1, 15))

        content.append(
            Paragraph(title, styles["Heading2"])
        )

        for item in result.get(key, []):

            content.append(
                Paragraph(
                    "• " + str(item),
                    styles["Normal"]
                )
            )

    pdf.build(content)

    buffer.seek(0)

    return buffer.getvalue()
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from io import BytesIO


def create_improved_resume_pdf(resume_text):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph(
            "PROFESSIONAL RESUME",
            styles["Title"]
        )
    )

    content.append(Spacer(1, 25))

    for line in resume_text.split("\n"):

        if line.strip():

            content.append(
                Paragraph(
                    line.replace("&", "&amp;"),
                    styles["Normal"]
                )
            )

            content.append(Spacer(1, 8))

    pdf.build(content)

    buffer.seek(0)

    return buffer.getvalue()