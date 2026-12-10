
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_pdf_report(components, validation_result):
    """
    Generate a PDF inspection report for a Smart CAD assembly.

    Returns PDF content as bytes.
    """

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        fontSize=22
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        textColor=colors.grey
    )

    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#17365D")
    )

    cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontSize=8,
        leading=10
    )

    story = []

    # Report heading
    story.append(Paragraph("SMART CAD", title_style))
    story.append(
        Paragraph(
            "3D Geometry Validation & Inspection Report",
            subtitle_style
        )
    )

    story.append(Spacer(1, 10 * mm))

    # Inspection information
    story.append(
        Paragraph("Inspection Summary", section_style)
    )

    status = (
        "VALID"
        if validation_result["is_valid"]
        else "REQUIRES ATTENTION"
    )

    summary_data = [
        ["Inspection Date", datetime.now().strftime("%d-%m-%Y %H:%M")],
        ["Total Components", str(validation_result["component_count"])],
        ["Validation Status", status],
        ["Total Errors", str(validation_result["total_errors"])],
        ["Total Warnings", str(validation_result["total_warnings"])]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[55 * mm, 100 * mm]
    )

    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8EEF5")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ])
    )

    story.append(summary_table)
    story.append(Spacer(1, 8 * mm))

    # Component details
    story.append(
        Paragraph("Component Details", section_style)
    )

    component_data = [
        ["ID", "Name", "Length", "Width", "Height", "Position (X,Y,Z)"]
    ]

    for component in components:

        component_data.append([
            str(component.component_id),
            Paragraph(escape(str(component.name)), cell_style),
            str(component.length),
            str(component.width),
            str(component.height),
            str(component.get_position())
        ])

    component_table = Table(
        component_data,
        colWidths=[
            12 * mm,
            38 * mm,
            20 * mm,
            20 * mm,
            20 * mm,
            50 * mm
        ],
        repeatRows=1
    )

    component_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F3F6FA")])
        ])
    )

    story.append(component_table)
    story.append(Spacer(1, 8 * mm))

    # Detected issues
    story.append(
        Paragraph("Detected Issues", section_style)
    )

    issues = validation_result["issues"]

    if issues:

        issue_data = [
            ["Severity", "Issue Type", "Description"]
        ]

        for issue in issues:

            issue_data.append([
                issue["severity"].upper(),
                issue["type"],
                Paragraph(
                    escape(issue["message"]),
                    cell_style
                )
            ])

        issue_table = Table(
            issue_data,
            colWidths=[30 * mm, 38 * mm, 112 * mm],
            repeatRows=1
        )

        issue_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("PADDING", (0, 0), (-1, -1), 6),
                ("VALIGN", (0, 0), (-1, -1), "TOP")
            ])
        )

        story.append(issue_table)

    else:
        story.append(
            Paragraph(
                "No validation issues detected.",
                styles["Normal"]
            )
        )

    story.append(Spacer(1, 10 * mm))

    story.append(
        Paragraph(
            "Generated automatically by Smart CAD.",
            subtitle_style
        )
    )

    document.build(story)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
