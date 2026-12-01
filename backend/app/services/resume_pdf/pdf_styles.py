from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT


def create_pdf_style(config: dict):
    base = getSampleStyleSheet()
    accent = HexColor(config["accent_color"])
    align = TA_CENTER if config.get("header_align") == "center" else TA_LEFT
    font_reg = config.get("font_regular", "Helvetica")
    font_bold = config.get("font_bold", "Helvetica-Bold")
    font_ital = config.get("font_italic", "Helvetica-Oblique")

    styles = {}
    styles["name"] = ParagraphStyle(
        "ResumeName",
        parent=base["Normal"],
        fontName=font_bold,
        fontSize=config["name_size"],
        leading=config["name_size"] + 4,
        alignment=align,
        textColor=accent,
        spaceAfter=4,
    )

    styles["contact"] = ParagraphStyle(
        "ResumeContact",
        parent=base["Normal"],
        fontName=font_reg,
        fontSize=8.5,
        leading=11,
        alignment=align,
        textColor=HexColor("#4B5563"),
        spaceAfter=6,
    )

    styles["heading"] = ParagraphStyle(
        "ResumeHeading",
        parent=base["Normal"],
        fontName=font_bold,
        fontSize=config["heading_size"],
        leading=config["heading_size"] + 3,
        alignment=TA_LEFT,
        textColor=accent,
        spaceBefore=config["section_spacing"],
        spaceAfter=3,
    )

    styles["body"] = ParagraphStyle(
        "ResumeBody",
        parent=base["Normal"],
        fontName=font_reg,
        fontSize=config["body_size"],
        leading=config["line_spacing"],
        textColor=HexColor("#1F2937"),
        spaceAfter=2.5,
    )

    styles["subheading"] = ParagraphStyle(
        "ResumeSubheading",
        parent=base["Normal"],
        fontName=font_bold,
        fontSize=config["body_size"],
        leading=config["line_spacing"],
        textColor=HexColor("#111827"),
        spaceAfter=1,
    )

    styles["small"] = ParagraphStyle(
        "ResumeSmall",
        parent=base["Normal"],
        fontName=font_ital,
        fontSize=max(config["body_size"] - 1, 7.5),
        leading=config["line_spacing"],
        textColor=HexColor("#4B5563"),
        spaceAfter=2,
    )

    return styles