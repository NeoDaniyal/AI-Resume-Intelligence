from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from app.services.resume_pdf.template_config import TEMPLATES
from app.services.resume_pdf.pdf_styles import create_pdf_style


def safe_text(value) -> str:
    """Escape user-provided text before using it inside ReportLab Paragraph markup."""
    if value is None:
        return ""
    return escape(str(value))


def build_header(story, personal_info, target_role, styles, config, content_width):
    """Render distinct headers per template style while keeping text selectable."""
    accent = colors.HexColor(config["accent_color"])
    header_style = config.get("header_style", "classic_rule")

    contact_items = [
        personal_info.email,
        personal_info.phone,
        personal_info.location,
        personal_info.linkedin,
        personal_info.github,
        personal_info.portfolio,
    ]
    contact_line = "  |  ".join(safe_text(item) for item in contact_items if item)

    name_para = Paragraph(safe_text(personal_info.full_name), styles["name"])
    role_para = (
        Paragraph(safe_text(target_role), styles["subheading"])
        if target_role
        else None
    )
    contact_para = (
        Paragraph(contact_line, styles["contact"]) if contact_line else None
    )

    if header_style == "modern_accent":
        # Left-aligned block with a bold vertical accent bar on the left edge
        inner_elements = [name_para]
        if role_para:
            inner_elements.append(role_para)
        if contact_para:
            inner_elements.append(contact_para)

        header_table = Table([[inner_elements]], colWidths=[content_width])
        header_table.setStyle(
            TableStyle(
                [
                    ("LINEBEFORE", (0, 0), (0, 0), 3.5, accent),
                    ("LEFTPADDING", (0, 0), (0, 0), 10),
                    ("RIGHTPADDING", (0, 0), (0, 0), 0),
                    ("TOPPADDING", (0, 0), (0, 0), 2),
                    ("BOTTOMPADDING", (0, 0), (0, 0), 2),
                ]
            )
        )
        story.append(header_table)
        story.append(Spacer(1, 6))

    elif header_style == "compact_inline":
        # Tight left-aligned header with a subtle bottom hairline
        story.append(name_para)
        if contact_para:
            story.append(contact_para)
        story.append(
            HRFlowable(
                width="100%",
                thickness=0.75,
                color=accent,
                spaceBefore=1,
                spaceAfter=4,
            )
        )

    else:
        # Classic centered header with double rule
        story.append(name_para)
        if contact_para:
            story.append(contact_para)
        story.append(
            HRFlowable(
                width="100%",
                thickness=1.2,
                color=accent,
                spaceBefore=2,
                spaceAfter=1.5,
            )
        )
        story.append(
            HRFlowable(
                width="100%",
                thickness=0.5,
                color=accent,
                spaceBefore=0,
                spaceAfter=6,
            )
        )


def add_section(story, title: str, styles: dict, config: dict, content_width: float) -> None:
    """Render section headings tailored to the selected template."""
    accent = colors.HexColor(config["accent_color"])
    section_style = config.get("section_style", "bottom_line")
    story.append(Spacer(1, config.get("section_spacing", 8)))

    if section_style == "tinted_bar":
        # Modern: Full-width light-tinted bar with left accent border
        bar_style = ParagraphStyle(
            "ModernSectionBar",
            parent=styles["heading"],
            spaceBefore=0,
            spaceAfter=0,
        )
        bar_table = Table(
            [[Paragraph(safe_text(title.upper()), bar_style)]],
            colWidths=[content_width],
        )
        bar_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#EFF6FF")),
                    ("LINEBEFORE", (0, 0), (0, 0), 3, accent),
                    ("LEFTPADDING", (0, 0), (0, 0), 7),
                    ("RIGHTPADDING", (0, 0), (0, 0), 6),
                    ("TOPPADDING", (0, 0), (0, 0), 3),
                    ("BOTTOMPADDING", (0, 0), (0, 0), 3),
                ]
            )
        )
        story.append(bar_table)
        story.append(Spacer(1, 5))

    elif section_style == "thin_line":
        # Compact: Tight uppercase heading with thin subtle rule
        story.append(Paragraph(safe_text(title.upper()), styles["heading"]))
        story.append(
            HRFlowable(
                width="100%",
                thickness=0.4,
                color=colors.HexColor("#9CA3AF"),
                spaceAfter=3,
            )
        )

    else:
        # Classic: Bold uppercase serif heading with crisp underline
        story.append(Paragraph(safe_text(title.upper()), styles["heading"]))
        story.append(
            HRFlowable(
                width="100%",
                thickness=0.8,
                color=accent,
                spaceAfter=5,
            )
        )


def add_split_row(
    story,
    left_markup: str,
    right_text: str,
    styles: dict,
    content_width: float,
) -> None:
    """Render title/organization on the left and date range right-aligned on the same line."""
    if not right_text:
        story.append(Paragraph(left_markup, styles["subheading"]))
        return

    right_style = ParagraphStyle(
        "RightDate",
        parent=styles["small"],
        alignment=TA_RIGHT,
        spaceAfter=0,
    )
    row_table = Table(
        [
            [
                Paragraph(left_markup, styles["subheading"]),
                Paragraph(safe_text(right_text), right_style),
            ]
        ],
        colWidths=[content_width * 0.72, content_width * 0.28],
    )
    row_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    story.append(row_table)


def add_bullet(story, text: str, styles: dict) -> None:
    if not text or not str(text).strip():
        return
    story.append(
        Paragraph(f"&bull;&nbsp;&nbsp;{safe_text(text)}", styles["body"])
    )


def generate_resume_pdf(resume_data) -> BytesIO:
    template_key = (resume_data.template or "classic").lower()
    config = TEMPLATES.get(template_key, TEMPLATES["classic"])
    styles = create_pdf_style(config)

    side_margin = 14 * mm if template_key == "compact" else 18 * mm
    page_width, _ = A4
    content_width = page_width - (2 * side_margin)

    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=side_margin,
        leftMargin=side_margin,
        topMargin=config["top_margin"],
        bottomMargin=config["bottom_margin"],
        title=f"{resume_data.personal_info.full_name} - Resume",
        author=resume_data.personal_info.full_name,
    )

    story = []
    build_header(
        story,
        resume_data.personal_info,
        resume_data.target_role,
        styles,
        config,
        content_width,
    )

    if resume_data.professional_summary:
        add_section(story, "Professional Summary", styles, config, content_width)
        story.append(
            Paragraph(safe_text(resume_data.professional_summary), styles["body"])
        )

    if resume_data.skills:
        add_section(story, "Skills", styles, config, content_width)
        skills_text = ", ".join(
            safe_text(skill) for skill in resume_data.skills if skill
        )
        story.append(Paragraph(skills_text, styles["body"]))

    if resume_data.experience:
        add_section(story, "Experience", styles, config, content_width)
        for experience in resume_data.experience:
            title_markup = (
                f"{safe_text(experience.job_title)} "
                f"<font color='#4B5563'>| {safe_text(experience.company)}</font>"
            )
            date_range = " - ".join(
                date for date in [experience.start_date, experience.end_date] if date
            )
            add_split_row(story, title_markup, date_range, styles, content_width)

            for responsibility in experience.responsibilities:
                add_bullet(story, responsibility, styles)
            story.append(Spacer(1, 3 if template_key == "compact" else 5))

    if resume_data.projects:
        add_section(story, "Projects", styles, config, content_width)
        for project in resume_data.projects:
            tech_inline = ""
            if project.technologies:
                techs = ", ".join(
                    safe_text(tech) for tech in project.technologies if tech
                )
                if template_key == "compact":
                    tech_inline = f" <font color='#4B5563'>({techs})</font>"
                else:
                    story.append(
                        Paragraph(safe_text(project.name), styles["subheading"])
                    )
                    story.append(
                        Paragraph(f"<i>Technologies: {techs}</i>", styles["small"])
                    )

            if template_key == "compact" or not project.technologies:
                story.append(
                    Paragraph(
                        f"{safe_text(project.name)}{tech_inline}",
                        styles["subheading"],
                    )
                )

            if project.description:
                story.append(
                    Paragraph(safe_text(project.description), styles["body"])
                )
            for achievement in project.achievements:
                add_bullet(story, achievement, styles)
            story.append(Spacer(1, 3 if template_key == "compact" else 5))

    if resume_data.education:
        add_section(story, "Education", styles, config, content_width)
        for education in resume_data.education:
            edu_markup = (
                f"{safe_text(education.degree)} "
                f"<font color='#4B5563'>| {safe_text(education.institution)}</font>"
            )
            dates = " - ".join(
                date for date in [education.start_date, education.end_date] if date
            )
            add_split_row(story, edu_markup, dates, styles, content_width)

            if education.grade:
                story.append(
                    Paragraph(f"Grade: {safe_text(education.grade)}", styles["body"])
                )
            story.append(Spacer(1, 2 if template_key == "compact" else 4))

    if resume_data.certifications:
        add_section(story, "Certifications", styles, config, content_width)
        for certification in resume_data.certifications:
            cert_label = (
                certification.name
                if hasattr(certification, "name")
                else certification
            )
            add_bullet(story, cert_label, styles)

    if resume_data.achievements:
        add_section(story, "Achievements", styles, config, content_width)
        for achievement in resume_data.achievements:
            add_bullet(story, achievement, styles)

    document.build(story)
    buffer.seek(0)
    return buffer