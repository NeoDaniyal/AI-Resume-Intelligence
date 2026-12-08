from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    FrameBreak,
    HRFlowable,
    KeepTogether,
    PageTemplate,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from app.services.resume_pdf.pdf_generator import _format_date_range, safe_text
from app.services.resume_pdf.schemas import CustomResumePDFRequest


def _build_custom_styles(layout) -> dict:
    base = getSampleStyleSheet()
    font_regular = layout.font_family
    font_bold = "Times-Bold" if font_regular == "Times-Roman" else "Helvetica-Bold"
    accent = colors.HexColor(layout.accent_color)

    return {
        "name": ParagraphStyle(
            "CustomName",
            parent=base["Normal"],
            fontName=font_bold,
            fontSize=21,
            leading=25,
            alignment=TA_CENTER if layout.header_style == "centered" else TA_LEFT,
            textColor=colors.white if layout.header_style == "banner" else colors.HexColor("#0F172A"),
            spaceAfter=2,
        ),
        "role": ParagraphStyle(
            "CustomRole",
            parent=base["Normal"],
            fontName=font_bold,
            fontSize=11,
            leading=14,
            alignment=TA_CENTER if layout.header_style == "centered" else TA_LEFT,
            textColor=colors.HexColor("#E2E8F0") if layout.header_style == "banner" else accent,
            spaceAfter=4,
        ),
        "contact": ParagraphStyle(
            "CustomContact",
            parent=base["Normal"],
            fontName=font_regular,
            fontSize=8.5,
            leading=11,
            alignment=TA_CENTER if layout.header_style == "centered" else TA_LEFT,
            textColor=colors.HexColor("#F8FAFC") if layout.header_style == "banner" else colors.HexColor("#475569"),
        ),
        "heading": ParagraphStyle(
            "CustomHeading",
            parent=base["Normal"],
            fontName=font_bold,
            fontSize=10,
            leading=13,
            textColor=accent,
            spaceBefore=6,
            spaceAfter=3,
        ),
        "subheading": ParagraphStyle(
            "CustomSubheading",
            parent=base["Normal"],
            fontName=font_bold,
            fontSize=9.5,
            leading=12,
            textColor=colors.HexColor("#0F172A"),
            spaceAfter=1,
        ),
        "body": ParagraphStyle(
            "CustomBody",
            parent=base["Normal"],
            fontName=font_regular,
            fontSize=9,
            leading=12.5,
            textColor=colors.HexColor("#1E293B"),
            spaceAfter=3,
        ),
        "small": ParagraphStyle(
            "CustomSmall",
            parent=base["Normal"],
            fontName=font_regular,
            fontSize=8.2,
            leading=11,
            textColor=colors.HexColor("#475569"),
            spaceAfter=2,
        ),
    }


def _render_section_header(elements: list, title: str, layout, styles: dict, width: float):
    accent = colors.HexColor(layout.accent_color)
    safe_width = max(width - 4, 40)

    if layout.section_style == "tinted_bar":
        bar = Table(
            [[Paragraph(safe_text(title.upper()), styles["heading"])]],
            colWidths=[safe_width],
        )
        bar.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#EFF6FF")),
                    ("LINEBEFORE", (0, 0), (0, 0), 3, accent),
                    ("LEFTPADDING", (0, 0), (0, 0), 6),
                    ("TOPPADDING", (0, 0), (0, 0), 2),
                    ("BOTTOMPADDING", (0, 0), (0, 0), 2),
                ]
            )
        )
        elements.append(Spacer(1, 5))
        elements.append(bar)
        elements.append(Spacer(1, 4))
    else:
        elements.append(Paragraph(safe_text(title.upper()), styles["heading"]))
        if layout.section_style == "underline":
            # Numeric width instead of "100%" avoids ReportLab nested-table LayoutError
            elements.append(
                HRFlowable(width=safe_width, thickness=0.7, color=accent, spaceAfter=4)
            )


def _render_section_content(section_key: str, data, layout, styles: dict, col_width: float) -> list:
    elements = []
    if section_key == "summary" and data.professional_summary:
        _render_section_header(elements, "Professional Summary", layout, styles, col_width)
        elements.append(Paragraph(safe_text(data.professional_summary), styles["body"]))

    elif section_key == "skills" and data.skills:
        clean = [safe_text(s) for s in data.skills if s and str(s).strip()]
        if clean:
            _render_section_header(elements, "Skills", layout, styles, col_width)
            if layout.skill_style == "bullets" or layout.layout_type != "single_column":
                for skill in clean:
                    elements.append(Paragraph(f"&bull;&nbsp;&nbsp;{skill}", styles["body"]))
            else:
                sep = "  •  " if layout.skill_style == "pills" else ", "
                elements.append(Paragraph(sep.join(clean), styles["body"]))

    elif section_key == "experience" and data.experience:
        _render_section_header(elements, "Work Experience", layout, styles, col_width)
        for exp in data.experience:
            dates = _format_date_range(exp.start_date, exp.end_date)
            block = [Paragraph(safe_text(exp.job_title), styles["subheading"])]
            meta = " • ".join(p for p in [safe_text(exp.company), safe_text(dates)] if p)
            if meta:
                block.append(Paragraph(meta, styles["small"]))
            for resp in exp.responsibilities or []:
                if resp and resp.strip():
                    block.append(Paragraph(f"&bull;&nbsp;&nbsp;{safe_text(resp)}", styles["body"]))
            elements.append(KeepTogether(block))
            elements.append(Spacer(1, 4))

    elif section_key == "projects" and data.projects:
        _render_section_header(elements, "Key Projects", layout, styles, col_width)
        for proj in data.projects:
            block = [Paragraph(safe_text(proj.name), styles["subheading"])]
            techs = ", ".join(safe_text(t) for t in (proj.technologies or []) if t)
            if techs:
                block.append(Paragraph(f"<i>{techs}</i>", styles["small"]))
            if proj.description:
                block.append(Paragraph(safe_text(proj.description), styles["body"]))
            elements.append(KeepTogether(block))
            elements.append(Spacer(1, 4))

    elif section_key == "education" and data.education:
        _render_section_header(elements, "Education", layout, styles, col_width)
        for edu in data.education:
            dates = _format_date_range(edu.start_date, edu.end_date)
            block = [Paragraph(safe_text(edu.degree), styles["subheading"])]
            meta = " • ".join(p for p in [safe_text(edu.institution), safe_text(dates)] if p)
            if meta:
                block.append(Paragraph(meta, styles["small"]))
            elements.append(KeepTogether(block))
            elements.append(Spacer(1, 3))

    elif section_key == "certifications" and data.certifications:
        _render_section_header(elements, "Certifications", layout, styles, col_width)
        for cert in data.certifications:
            label = cert.name if hasattr(cert, "name") else cert
            if label:
                elements.append(Paragraph(f"&bull;&nbsp;&nbsp;{safe_text(label)}", styles["body"]))

    elif section_key == "achievements" and data.achievements:
        _render_section_header(elements, "Achievements", layout, styles, col_width)
        for ach in data.achievements:
            if ach:
                elements.append(Paragraph(f"&bull;&nbsp;&nbsp;{safe_text(ach)}", styles["body"]))

    return elements


def _build_header_flowables(request: CustomResumePDFRequest, layout, styles: dict, content_width: float) -> list:
    accent = colors.HexColor(layout.accent_color)
    info = request.personal_info
    contact_items = [
        info.email,
        info.phone,
        info.location,
        info.linkedin,
        info.github,
        info.portfolio,
    ]
    contact_line = "  •  ".join(safe_text(c) for c in contact_items if c and str(c).strip())

    header_items = [Paragraph(safe_text(info.full_name), styles["name"])]
    if request.target_role:
        header_items.append(Paragraph(safe_text(request.target_role), styles["role"]))
    if contact_line:
        header_items.append(Paragraph(contact_line, styles["contact"]))

    flow = []
    if layout.header_style == "banner":
        banner = Table([[header_items]], colWidths=[content_width])
        banner.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, 0), accent),
                    ("LEFTPADDING", (0, 0), (0, 0), 14),
                    ("RIGHTPADDING", (0, 0), (0, 0), 14),
                    ("TOPPADDING", (0, 0), (0, 0), 10),
                    ("BOTTOMPADDING", (0, 0), (0, 0), 10),
                ]
            )
        )
        flow.append(banner)
        flow.append(Spacer(1, 8))
    elif layout.header_style == "left_accent":
        box = Table([[header_items]], colWidths=[content_width])
        box.setStyle(
            TableStyle(
                [
                    ("LINEBEFORE", (0, 0), (0, 0), 3.5, accent),
                    ("LEFTPADDING", (0, 0), (0, 0), 10),
                ]
            )
        )
        flow.append(box)
        flow.append(Spacer(1, 8))
    else:
        flow.extend(header_items)
        flow.append(
            HRFlowable(width=content_width, thickness=1, color=accent, spaceBefore=4, spaceAfter=8)
        )
    return flow


def generate_custom_resume_pdf(request: CustomResumePDFRequest) -> BytesIO:
    layout = request.custom_layout
    styles = _build_custom_styles(layout)
    margin = 16 * mm
    page_width, page_height = A4
    content_width = page_width - (2 * margin)
    buffer = BytesIO()

    # Single-column layout
    if layout.layout_type == "single_column":
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=margin,
            rightMargin=margin,
            topMargin=margin,
            bottomMargin=margin,
            title=f"{request.personal_info.full_name} - Custom Resume",
        )
        story = _build_header_flowables(request, layout, styles, content_width)
        ordered = layout.main_sections + [
            s for s in layout.sidebar_sections if s not in layout.main_sections
        ]
        for sec in ordered:
            story.extend(_render_section_content(sec, request, layout, styles, content_width))
        doc.build(story)
        buffer.seek(0)
        return buffer

    # Two-column layout using native ReportLab Frames (supports multi-page & sidebar background)
    header_height = 28 * mm
    body_top_y = page_height - margin - header_height
    body_height = body_top_y - margin
    gap = 6 * mm
    side_width = (content_width - gap) * 0.33
    main_width = (content_width - gap) * 0.67

    if layout.layout_type == "two_column_left":
        side_x = margin
        main_x = margin + side_width + gap
    else:
        main_x = margin
        side_x = margin + main_width + gap

    sidebar_bg_color = colors.HexColor(layout.sidebar_bg)

    def _draw_sidebar_bg(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(sidebar_bg_color)
        canvas.rect(side_x, margin, side_width, body_height, stroke=0, fill=1)
        canvas.restoreState()

    header_frame = Frame(
        margin,
        body_top_y,
        content_width,
        header_height,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
        id="header",
    )
    side_frame = Frame(
        side_x,
        margin,
        side_width,
        body_height,
        leftPadding=8,
        rightPadding=8,
        topPadding=6,
        bottomPadding=6,
        id="sidebar",
    )
    main_frame = Frame(
        main_x,
        margin,
        main_width,
        body_height,
        leftPadding=6,
        rightPadding=6,
        topPadding=6,
        bottomPadding=6,
        id="main",
    )

    doc = BaseDocTemplate(
        buffer,
        pagesize=A4,
        title=f"{request.personal_info.full_name} - Custom Resume",
    )
    doc.addPageTemplates(
        [
            PageTemplate(
                id="TwoCol",
                frames=[header_frame, side_frame, main_frame],
                onPage=_draw_sidebar_bg,
            )
        ]
    )

    story = []
    story.extend(_build_header_flowables(request, layout, styles, content_width))
    story.append(FrameBreak())

    for sec in layout.sidebar_sections:
        story.extend(_render_section_content(sec, request, layout, styles, side_width - 16))
    story.append(FrameBreak())

    for sec in layout.main_sections:
        story.extend(_render_section_content(sec, request, layout, styles, main_width - 12))

    doc.build(story)
    buffer.seek(0)
    return buffer