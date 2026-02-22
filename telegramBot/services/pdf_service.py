"""PDF export service using ReportLab — matches Stitch design."""
import io
import logging
from datetime import date
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
)
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics import renderPDF

logger = logging.getLogger(__name__)

# Brand colors
GREEN = colors.HexColor("#2ECC40")
LIGHT_GREEN = colors.HexColor("#E8F8E8")
DARK_GRAY = colors.HexColor("#333333")
MID_GRAY = colors.HexColor("#666666")
LIGHT_GRAY = colors.HexColor("#EEEEEE")


def _progress_bar_drawing(pct: float, width=80, height=8) -> Drawing:
    """Create a small green progress bar as a Drawing."""
    d = Drawing(width, height)
    # Background
    d.add(Rect(0, 0, width, height, fillColor=LIGHT_GRAY, strokeColor=None))
    # Fill
    fill_w = min(pct / 100.0, 1.0) * width
    if fill_w > 0:
        d.add(Rect(0, 0, fill_w, height, fillColor=GREEN, strokeColor=None))
    return d


def generate_daily_pdf(user_name: str, target_date: date, totals: dict, targets: dict) -> bytes:
    """Generate a branded daily PDF report."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
    )

    styles = getSampleStyleSheet()
    w = doc.width

    # Custom styles
    title_style = ParagraphStyle(
        "BrandTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=18,
        textColor=DARK_GRAY,
        spaceAfter=2 * mm,
    )
    subtitle_style = ParagraphStyle(
        "SubTitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        textColor=MID_GRAY,
    )
    section_style = ParagraphStyle(
        "Section",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        textColor=DARK_GRAY,
        spaceBefore=6 * mm,
        spaceAfter=3 * mm,
    )
    body_style = ParagraphStyle(
        "BodyText2",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        textColor=DARK_GRAY,
        spaceAfter=1 * mm,
    )
    meal_header_style = ParagraphStyle(
        "MealHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        textColor=GREEN,
        spaceBefore=3 * mm,
        spaceAfter=1.5 * mm,
    )
    footer_style = ParagraphStyle(
        "Footer",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        textColor=MID_GRAY,
        alignment=TA_CENTER,
    )

    elements = []
    doc_id = f"SMP-{target_date.strftime('%Y-%m%d')}"

    # ── HEADER ──
    header_data = [
        [
            Paragraph('<font color="#2ECC40"><b>⬡ SCANMYPLATE</b></font>', styles["Normal"]),
            Paragraph(f'<font size="8" color="#999999">DOCUMENT ID<br/><b>{doc_id}</b></font>', ParagraphStyle("right", parent=styles["Normal"], alignment=TA_RIGHT, fontSize=8)),
        ]
    ]
    header_table = Table(header_data, colWidths=[w * 0.6, w * 0.4])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 2 * mm))

    elements.append(Paragraph("Daily Report", title_style))
    elements.append(Paragraph(user_name, ParagraphStyle("Name", parent=body_style, fontSize=12, textColor=DARK_GRAY)))
    elements.append(Paragraph(target_date.strftime("%A, %B %d, %Y"), subtitle_style))
    elements.append(Spacer(1, 2 * mm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=LIGHT_GRAY))

    # ── NUTRIENT SUMMARY ──
    elements.append(Paragraph("📊 NUTRIENT SUMMARY", section_style))

    # Build nutrient rows
    nutrients = [
        ("Calories", totals.get("calories", 0), "kcal", targets.get("daily_calories", 2000)),
        ("Protein", totals.get("protein_g", 0), "g", targets.get("protein_g", 100)),
        ("Carbs", totals.get("carbs_g", 0), "g", targets.get("carbs_g", 200)),
        ("Fat", totals.get("fat_g", 0), "g", targets.get("fat_g", 65)),
    ]

    # Table header row
    header_row = [
        Paragraph('<font size="8" color="#999999"><b>NUTRIENT</b></font>', styles["Normal"]),
        Paragraph('<font size="8" color="#999999"><b>CONSUMED</b></font>', styles["Normal"]),
        Paragraph('<font size="8" color="#999999"><b>TARGET</b></font>', styles["Normal"]),
        Paragraph('<font size="8" color="#999999"><b>% OF GOAL</b></font>', ParagraphStyle("R", parent=styles["Normal"], alignment=TA_RIGHT, fontSize=8)),
        "",  # progress bar column
    ]
    table_data = [header_row]

    for name, consumed, unit, target in nutrients:
        pct = (consumed / max(target, 1)) * 100
        consumed_fmt = f"{consumed:.0f}" if name == "Calories" else f"{consumed:.1f}"

        row = [
            Paragraph(f'<font size="10"><b>{name}</b></font>', body_style),
            Paragraph(f'<font size="10">{consumed_fmt}{unit}</font>', body_style),
            Paragraph(f'<font size="10" color="#999999">{target}{unit}</font>', body_style),
            Paragraph(f'<font size="10"><b>{pct:.0f}%</b></font>',
                       ParagraphStyle("R", parent=body_style, alignment=TA_RIGHT)),
            _progress_bar_drawing(pct, width=70, height=6),
        ]
        table_data.append(row)

    col_widths = [w * 0.20, w * 0.20, w * 0.18, w * 0.15, w * 0.20]
    nutrient_table = Table(table_data, colWidths=col_widths, rowHeights=[20, 28, 28, 28, 28])
    nutrient_table.setStyle(TableStyle([
        # Header underline
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, LIGHT_GRAY),
        # Row separators
        ("LINEBELOW", (0, 1), (-1, -1), 0.3, LIGHT_GRAY),
        # Vertical alignment
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        # No outer border
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(nutrient_table)
    elements.append(Spacer(1, 4 * mm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=LIGHT_GRAY))

    # ── MEAL BREAKDOWN ──
    elements.append(Paragraph("🍽 MEAL BREAKDOWN", section_style))

    meals = totals.get("meals_by_type", {})
    has_meals = False
    for meal_type, foods in meals.items():
        if foods:
            has_meals = True
            elements.append(Paragraph(f'<font color="#2ECC40">● </font><b>{meal_type.title()}</b>', meal_header_style))
            for food_str in foods:
                elements.append(Paragraph(f'&nbsp;&nbsp;&nbsp;&nbsp;{food_str}', body_style))
            elements.append(Spacer(1, 2 * mm))

    if not has_meals:
        elements.append(Paragraph("No meals logged for this day.", body_style))

    # ── FOOTER ──
    elements.append(Spacer(1, 10 * mm))
    elements.append(HRFlowable(width="100%", thickness=0.3, color=LIGHT_GRAY))
    elements.append(Spacer(1, 2 * mm))

    footer_data = [
        [
            Paragraph('<font size="7" color="#AAAAAA">GENERATED BY SCANMYPLATE AI</font>', ParagraphStyle("L", parent=styles["Normal"], fontSize=7, textColor=MID_GRAY)),
            Paragraph(f'<font size="7" color="#AAAAAA">PAGE 1 OF 1</font>', ParagraphStyle("R", parent=styles["Normal"], fontSize=7, alignment=TA_RIGHT, textColor=MID_GRAY)),
        ]
    ]
    footer_table = Table(footer_data, colWidths=[w * 0.5, w * 0.5])
    footer_table.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    elements.append(footer_table)

    doc.build(elements)
    return buf.getvalue()
