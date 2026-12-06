from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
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
    return escape(str(value).strip())


def _format_date_range(start_date: str | None, end_date: str | None) -> str:
    parts = [str(d).strip() for d in (start_date, end_date) if d and str(d).strip()]
    return " – ".join(parts)


def build_header(story, personal_info, target_role, styles, config, content_width):
    """Render template headers aligned with LiveResumePreview while keeping text selectable."""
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
    contact_line = "  •  ".join(
        safe_text(item) for item in contact_items if item and str(item).strip()
    )

    name_para = Paragraph(safe_text(personal_info.full_name), styles["name"])
    modern_role_style = ParagraphStyle(
        "ModernHeaderRole",
        parent=styles["subheading"],
        textColor=accent,
        spaceBefore=1,
        spaceAfter=3,
    )
    centered_role_style = ParagraphStyle(
        "CenteredHeaderRole",
        parent=styles["subheading"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#4B5563"),
        spaceBefore=1,
        spaceAfter=3,
    )
    role_para = (
        Paragraph(
            safe_text(target_role),
            modern_role_style if header_style == "modern_accent" else centered_role_style,
        )
        if target_role and str(target_role).strip()
        else None
    )
    contact_para = (
        Paragraph(contact_line, styles["contact"]) if contact_line else None
    )

    if header_style == "modern_accent":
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
        story.append(
            HRFlowable(
                width="100%",
                thickness=0.6,
                color=colors.HexColor("#E2E8F0"),
                spaceBefore=6,
                spaceAfter=4,
            )
        )

    elif header_style == "compact_inline":
        story.append(name_para)
        if role_para:
            story.append(role_para)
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
        story.append(name_para)
        if role_para:
            story.append(role_para)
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
    """Render section headings matching LiveResumePreview."""
    accent = colors.HexColor(config["accent_color"])
    section_style = config.get("section_style", "bottom_line")
    story.append(Spacer(1, config.get("section_spacing", 8)))

    story.append(Paragraph(safe_text(title.upper()), styles["heading"]))
    rule_color = (
        colors.HexColor("#CBD5E1")
        if section_style in ("tinted_bar", "thin_line")
        else accent
    )
    rule_thickness = 0.5 if section_style in ("tinted_bar", "thin_line") else 0.8
    story.append(
        HRFlowable(
            width="100%",
            thickness=rule_thickness,
            color=rule_color,
            spaceAfter=5,
        )
    )


def build_split_row(
    left_markup: str,
    right_text: str,
    styles: dict,
    content_width: float,
    right_width_ratio: float = 0.32,
):
    """Build a left-title / right-meta flowable row aligned with LiveResumePreview."""
    if not right_text:
        return Paragraph(left_markup, styles["subheading"])

    right_style = ParagraphStyle(
        "RightMeta",
        parent=styles["small"],
        alignment=TA_RIGHT,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=0,
    )
    row_table = Table(
        [
            [
                Paragraph(left_markup, styles["subheading"]),
                Paragraph(safe_text(right_text), right_style),
            ]
        ],
        colWidths=[
            content_width * (1.0 - right_width_ratio),
            content_width * right_width_ratio,
        ],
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
    return row_table


def make_bullet(text: str, styles: dict) -> Paragraph | None:
    if not text or not str(text).strip():
        return None
    return Paragraph(f"&bull;&nbsp;&nbsp;{safe_text(text)}", styles["body"])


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

    if resume_data.professional_summary and resume_data.professional_summary.strip():
        add_section(story, "Professional Summary", styles, config, content_width)
        story.append(
            Paragraph(safe_text(resume_data.professional_summary), styles["body"])
        )

    if resume_data.skills:
        clean_skills = [safe_text(s) for s in resume_data.skills if s and str(s).strip()]
        if clean_skills:
            add_section(story, "Technical & Core Skills", styles, config, content_width)
            story.append(Paragraph("  •  ".join(clean_skills), styles["body"]))

    if resume_data.experience:
        add_section(story, "Work Experience", styles, config, content_width)
        for experience in resume_data.experience:
            date_range = _format_date_range(experience.start_date, experience.end_date)
            block = [
                build_split_row(
                    safe_text(experience.job_title),
                    date_range,
                    styles,
                    content_width,
                )
            ]

            sub_parts = [
                safe_text(part)
                for part in (
                    experience.company,
                    getattr(experience, "location", None),
                )
                if part and str(part).strip()
            ]
            if sub_parts:
                block.append(
                    Paragraph(
                        f"<font color='#4B5563'>{' • '.join(sub_parts)}</font>",
                        styles["small"],
                    )
                )

            responsibilities = [
                r.strip() for r in (experience.responsibilities or []) if r and str(r).strip()
            ]
            if len(responsibilities) == 1:
                block.append(Paragraph(safe_text(responsibilities[0]), styles["body"]))
            else:
                for responsibility in responsibilities:
                    bullet = make_bullet(responsibility, styles)
                    if bullet:
                        block.append(bullet)

            story.append(KeepTogether(block))
            story.append(Spacer(1, 3 if template_key == "compact" else 5))

    if resume_data.projects:
        add_section(story, "Key Projects", styles, config, content_width)
        for project in resume_data.projects:
            clean_techs = [
                safe_text(tech)
                for tech in (project.technologies or [])
                if tech and str(tech).strip()
            ]
            techs = ", ".join(clean_techs)

            block = [
                build_split_row(
                    safe_text(project.name),
                    techs,
                    styles,
                    content_width,
                    right_width_ratio=0.45,
                )
            ]

            clean_achievements = [
                a.strip() for a in (project.achievements or []) if a and str(a).strip()
            ]
            desc = (project.description or "").strip()
            if desc and desc != " ".join(clean_achievements):
                block.append(Paragraph(safe_text(desc), styles["body"]))

            for achievement in clean_achievements:
                bullet = make_bullet(achievement, styles)
                if bullet:
                    block.append(bullet)

            story.append(KeepTogether(block))
            story.append(Spacer(1, 3 if template_key == "compact" else 5))

    if resume_data.education:
        add_section(story, "Education", styles, config, content_width)
        for education in resume_data.education:
            dates = _format_date_range(education.start_date, education.end_date)
            block = [
                build_split_row(
                    safe_text(education.degree),
                    dates,
                    styles,
                    content_width,
                )
            ]
            if education.institution and education.institution.strip():
                inst_line = safe_text(education.institution)
                if education.grade and education.grade.strip():
                    inst_line += f"  •  Grade: {safe_text(education.grade)}"
                block.append(
                    Paragraph(
                        f"<font color='#4B5563'>{inst_line}</font>",
                        styles["small"],
                    )
                )

            story.append(KeepTogether(block))
            story.append(Spacer(1, 2 if template_key == "compact" else 4))

    if resume_data.certifications:
        add_section(story, "Certifications", styles, config, content_width)
        cert_labels = [
            safe_text(cert.name if hasattr(cert, "name") else cert)
            for cert in resume_data.certifications
            if cert and str(cert.name if hasattr(cert, "name") else cert).strip()
        ]
        if cert_labels:
            story.append(Paragraph("  •  ".join(cert_labels), styles["body"]))

    if resume_data.achievements:
        add_section(story, "Achievements", styles, config, content_width)
        for achievement in resume_data.achievements:
            bullet = make_bullet(achievement, styles)
            if bullet:
                story.append(bullet)

    document.build(story)
    buffer.seek(0)
    return buffer