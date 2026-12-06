from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT


def create_pdf_style(config: dict) -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    accent = HexColor(config["accent_color"])
    body_color = HexColor(config.get("body_color", "#1F2937"))
    muted_color = HexColor(config.get("muted_color", "#4B5563"))
    dark_color = HexColor(config.get("dark_color", "#111827"))

    align = TA_CENTER if config.get("header_align") == "center" else TA_LEFT
    font_reg = config.get("font_regular", "Helvetica")
    font_bold = config.get("font_bold", "Helvetica-Bold")
    font_ital = config.get("font_italic", "Helvetica-Oblique")

    body_size = config["body_size"]
    line_spacing = config["line_spacing"]
    contact_size = config.get("contact_size", max(body_size - 1, 7.5))

    styles: dict[str, ParagraphStyle] = {}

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
        fontSize=contact_size,
        leading=contact_size + 2.5,
        alignment=align,
        textColor=muted_color,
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
        fontSize=body_size,
        leading=line_spacing,
        textColor=body_color,
        spaceAfter=2.5,
    )

    styles["subheading"] = ParagraphStyle(
        "ResumeSubheading",
        parent=base["Normal"],
        fontName=font_bold,
        fontSize=body_size,
        leading=line_spacing,
        textColor=dark_color,
        spaceAfter=1,
    )

    styles["small"] = ParagraphStyle(
        "ResumeSmall",
        parent=base["Normal"],
        fontName=font_ital,
        fontSize=max(body_size - 1, 7.5),
        leading=line_spacing,
        textColor=muted_color,
        spaceAfter=2,
    )

    return styles


# Alias for backward compatibility
create_pdf_styles = create_pdf_style