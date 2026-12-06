from typing import Any

TEMPLATES: dict[str, dict[str, Any]] = {
    "classic": {
        "label": "Classic",
        "description": "Traditional serif typography with centered header and double rules.",
        "font_regular": "Times-Roman",
        "font_bold": "Times-Bold",
        "font_italic": "Times-Italic",
        "accent_color": "#111827",
        "body_color": "#1F2937",
        "muted_color": "#4B5563",
        "dark_color": "#111827",
        "header_align": "center",
        "header_style": "classic_rule",
        "section_style": "bottom_line",
        "name_size": 21,
        "contact_size": 8.5,
        "heading_size": 11.5,
        "body_size": 10,
        "line_spacing": 13,
        "section_spacing": 9,
        "top_margin": 42,
        "bottom_margin": 42,
    },
    "modern": {
        "label": "Modern",
        "description": "Clean sans-serif layout with left accent bar and tinted section headers.",
        "font_regular": "Helvetica",
        "font_bold": "Helvetica-Bold",
        "font_italic": "Helvetica-Oblique",
        "accent_color": "#1D4ED8",
        "body_color": "#1F2937",
        "muted_color": "#4B5563",
        "dark_color": "#111827",
        "header_align": "left",
        "header_style": "modern_accent",
        "section_style": "tinted_bar",
        "name_size": 24,
        "contact_size": 8.5,
        "heading_size": 11,
        "body_size": 9.5,
        "line_spacing": 12.5,
        "section_spacing": 10,
        "top_margin": 36,
        "bottom_margin": 36,
    },
    "compact": {
        "label": "Compact",
        "description": "Space-efficient single-column layout designed for experience-rich resumes.",
        "font_regular": "Helvetica",
        "font_bold": "Helvetica-Bold",
        "font_italic": "Helvetica-Oblique",
        "accent_color": "#374151",
        "body_color": "#1F2937",
        "muted_color": "#4B5563",
        "dark_color": "#111827",
        "header_align": "left",
        "header_style": "compact_inline",
        "section_style": "thin_line",
        "name_size": 18,
        "contact_size": 7.5,
        "heading_size": 10,
        "body_size": 8.5,
        "line_spacing": 10.5,
        "section_spacing": 5,
        "top_margin": 24,
        "bottom_margin": 24,
    },
}


def get_template_config(template_name: str | None) -> dict[str, Any]:
    key = (template_name or "classic").strip().lower()
    return TEMPLATES.get(key, TEMPLATES["classic"])


def list_templates() -> list[dict[str, str]]:
    return [
        {
            "id": key,
            "label": cfg["label"],
            "description": cfg["description"],
            "accent_color": cfg["accent_color"],
        }
        for key, cfg in TEMPLATES.items()
    ]