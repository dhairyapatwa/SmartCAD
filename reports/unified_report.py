
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


def generate_unified_report(
    cad_data,
    cad_analysis=None,
    engineering_assessment=None,
    manufacturing_result=None,
    process_plan=None,
    revision_result=None
):
    """Generate a unified Smart CAD engineering assessment PDF."""

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=27,
        alignment=TA_CENTER,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#174A6E"),
        spaceBefore=14,
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="SmallText",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11
    ))

    story = []

    def add_heading(text):
        story.append(Paragraph(escape(str(text)), styles["SectionHeading"]))

    def add_text(text):
        story.append(Paragraph(
            escape(str(text)),
            styles["BodyText"]
        ))
        story.append(Spacer(1, 5))

    def add_table(headers, rows):
        data = [[
            Paragraph(f"<b>{escape(str(value))}</b>", styles["SmallText"])
            for value in headers
        ]]

        for row in rows:
            data.append([
                Paragraph(escape(str(value)), styles["SmallText"])
                for value in row
            ])

        if len(data) == 1:
            data.append([
                Paragraph("No data available", styles["SmallText"])
            ] + [""] * (len(headers) - 1))

        table = Table(data, repeatRows=1, hAlign="LEFT")

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#174A6E")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F2F5F7")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
        ]))

        story.append(table)
        story.append(Spacer(1, 8))

    # -------------------------------------------------
    # TITLE
    # -------------------------------------------------

    story.append(Paragraph(
        "SMART CAD",
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "Integrated Engineering Intelligence Report",
        styles["Heading2"]
    ))

    story.append(Spacer(1, 12))

    # -------------------------------------------------
    # 1. CAD MODEL OVERVIEW
    # -------------------------------------------------

    add_heading("1. CAD Assembly Overview")

    dimensions = cad_data.get("assembly_dimensions", {})

    if isinstance(dimensions, dict):
        dimension_text = ", ".join(
            f"{key}: {value}"
            for key, value in dimensions.items()
        )
    else:
        dimension_text = str(dimensions)

    add_table(
        ["Parameter", "Value"],
        [
            ["File", cad_data.get("file_name", "Uploaded CAD model")],
            ["Total solids", cad_data.get("total_parts", len(cad_data.get("parts", [])))],
            ["Assembly dimensions", dimension_text],
            ["Total volume", cad_data.get("total_volume", "N/A")],
            ["Total surface area", cad_data.get("total_surface_area", "N/A")]
        ]
    )

    part_rows = []

    for part in cad_data.get("parts", []):
        part_rows.append([
            part.get("name", part.get("id", "Unknown")),
            part.get("length", "N/A"),
            part.get("width", "N/A"),
            part.get("height", "N/A"),
            part.get("volume", "N/A")
        ])

    add_table(
        ["Component", "Length", "Width", "Height", "Volume"],
        part_rows
    )

    # -------------------------------------------------
    # 2. GEOMETRY VALIDATION
    # -------------------------------------------------

    add_heading("2. Geometry and Assembly Validation")

    if cad_analysis:
        add_table(
            ["Validation metric", "Result"],
            [
                ["Collisions", cad_analysis.get("total_collisions", "N/A")],
                ["Clearance warnings", cad_analysis.get("total_clearance_warnings", "N/A")],
                ["Invalid parts", cad_analysis.get("total_invalid_parts", "N/A")],
                ["Overall validity", cad_analysis.get("is_valid", "N/A")]
            ]
        )

        collisions = cad_analysis.get("collisions", [])

        if collisions:
            add_text("Detected collision details:")
            add_table(
                ["Component A", "Component B", "Intersection volume"],
                [
                    [
                        item.get("component_1", item.get("part_1", "N/A")),
                        item.get("component_2", item.get("part_2", "N/A")),
                        item.get("intersection_volume", "N/A")
                    ]
                    for item in collisions
                ]
            )
    else:
        add_text("Assembly validation results were not supplied.")

    # -------------------------------------------------
    # 3. ENGINEERING ASSESSMENT
    # -------------------------------------------------

    add_heading("3. Engineering Risk Assessment")

    if engineering_assessment:
        add_table(
            ["Metric", "Result"],
            [
                ["Engineering quality score",
                 f"{engineering_assessment.get('quality_score', 'N/A')}/100"],
                ["Engineering status",
                 engineering_assessment.get("engineering_status", "N/A")],
                ["Total findings",
                 engineering_assessment.get("total_findings", 0)]
            ]
        )

        findings = engineering_assessment.get("findings", [])

        add_table(
            ["Issue", "Severity", "Source", "Explanation", "Recommendation"],
            [
                [
                    item.get("issue", "N/A"),
                    item.get("severity", "N/A"),
                    item.get("source", "N/A"),
                    item.get("explanation", "N/A"),
                    item.get("recommendation", "N/A")
                ]
                for item in findings
            ]
        )
    else:
        add_text("Engineering assessment was not generated.")

    # -------------------------------------------------
    # 4. MANUFACTURABILITY
    # -------------------------------------------------

    add_heading("4. Manufacturability Analysis")

    if manufacturing_result:
        add_table(
            ["Metric", "Result"],
            [
                ["Overall status",
                 manufacturing_result.get("overall_status", "N/A")],
                ["Total findings",
                 manufacturing_result.get("total_findings", 0)],
                ["Detected cylindrical features",
                 manufacturing_result.get("detected_cylindrical_features", 0)],
                ["Through-hole candidates",
                 manufacturing_result.get("through_hole_candidates", 0)]
            ]
        )

        findings = manufacturing_result.get("findings", [])

        add_table(
            ["Part", "Issue", "Severity", "Explanation"],
            [
                [
                    item.get("part", "N/A"),
                    item.get("type", "N/A"),
                    item.get("severity", "N/A"),
                    item.get("message", "N/A")
                ]
                for item in findings
            ]
        )
    else:
        add_text("Manufacturability analysis was not supplied.")

    # -------------------------------------------------
    # 5. MACHINING PLAN
    # -------------------------------------------------

    add_heading("5. Suggested Machining Operations")

    if process_plan:
        add_table(
            ["Metric", "Result"],
            [
                ["Suggested operations",
                 process_plan.get("total_operations", 0)],
                ["Manufacturing warnings",
                 process_plan.get("total_warnings", 0)]
            ]
        )

        add_table(
            [
                "Part",
                "Feature",
                "Diameter (mm)",
                "Estimated depth (mm)",
                "Orientation",
                "Suggested operation"
            ],
            [
                [
                    item.get("part", "N/A"),
                    item.get("feature", "N/A"),
                    item.get("diameter_mm", "N/A"),
                    item.get("estimated_depth_mm", "N/A"),
                    item.get("orientation", "N/A"),
                    item.get("suggested_operation", "N/A")
                ]
                for item in process_plan.get("operations", [])
            ]
        )

        for warning in process_plan.get("warnings", []):
            add_text(
                f"Warning — {warning.get('part', 'Unknown')}: "
                f"{warning.get('message', '')}"
            )

        add_text(process_plan.get("limitations", ""))
    else:
        add_text("Machining process plan was not generated.")

    # -------------------------------------------------
    # 6. REVISION COMPARISON
    # -------------------------------------------------

    add_heading("6. Design Revision Impact")

    if revision_result:
        add_table(
            ["Metric", "Result"],
            [
                ["Total changes", revision_result.get("total_changes", 0)],
                ["Identical revisions", revision_result.get("identical", "N/A")]
            ]
        )

        changes = revision_result.get("changes", [])

        add_table(
            ["Change details"],
            [[str(item)] for item in changes]
        )
    else:
        add_text("No revision comparison was supplied.")

    # -------------------------------------------------
    # DISCLAIMER
    # -------------------------------------------------

    story.append(Spacer(1, 15))
    add_heading("Engineering Review Disclaimer")

    add_text(
        "This report contains automated geometry analysis and "
        "rule-based engineering recommendations. Feature recognition, "
        "manufacturing classifications and risk scores may be heuristic. "
        "Machining operations are preliminary suggestions, not validated "
        "CNC toolpaths. Final design, safety and manufacturing decisions "
        "must be reviewed by qualified engineering professionals."
    )

    document.build(story)

    buffer.seek(0)
    return buffer.getvalue()
