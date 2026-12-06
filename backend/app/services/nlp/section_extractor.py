import re

SECTION_ALIASES: dict[str, list[str]] = {
    "summary": [
        "summary",
        "professional summary",
        "executive summary",
        "profile",
        "about me",
        "career objective",
        "objective",
    ],
    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "work history",
        "internship experience",
        "internships",
        "relevant experience",
    ],
    "education": [
        "education",
        "academic background",
        "academic qualifications",
        "educational qualifications",
        "qualifications",
    ],
    "skills": [
        "skills",
        "technical skills",
        "core competencies",
        "key skills",
        "technologies",
        "tech stack",
        "tools & technologies",
        "tools and technologies",
    ],
    "projects": [
        "projects",
        "personal projects",
        "academic projects",
        "key projects",
        "project experience",
    ],
    "certifications": [
        "certifications",
        "certificates",
        "licenses",
        "licenses & certifications",
        "licenses and certifications",
        "courses & certifications",
    ],
    "achievements": [
        "achievements",
        "awards",
        "honors",
        "honors & awards",
        "awards and achievements",
        "accomplishments",
    ],
}

# Precompile lookup map for fast exact matching
_ALIAS_TO_SECTION: dict[str, str] = {
    alias: section
    for section, aliases in SECTION_ALIASES.items()
    for alias in aliases
}

_DECORATION_RE = re.compile(r"^[#=*•\-–—_|\s]+|[#=*•\-–—_|:\s]+$")


def identify_section(line: str) -> tuple[str | None, str]:
    """
    Identify if a line is a section heading.
    Returns (section_name, inline_remainder) so inline headings like
    'Skills: Python, React' preserve 'Python, React' instead of dropping it.
    """
    stripped = line.strip()
    if not stripped or len(stripped) > 120:
        return None, ""

    # 1. Check exact heading match after stripping decorative symbols
    cleaned = _DECORATION_RE.sub("", stripped).lower().strip()
    if cleaned in _ALIAS_TO_SECTION:
        return _ALIAS_TO_SECTION[cleaned], ""

    # 2. Check inline heading pattern: "Heading: remaining content"
    if ":" in stripped:
        prefix, remainder = stripped.split(":", 1)
        cleaned_prefix = _DECORATION_RE.sub("", prefix).lower().strip()
        if cleaned_prefix in _ALIAS_TO_SECTION:
            return _ALIAS_TO_SECTION[cleaned_prefix], remainder.strip()

    return None, ""


def extract_sections(text: str) -> dict[str, str]:
    if not text or not text.strip():
        return {}

    sections: dict[str, list[str]] = {}
    current_section = "other"

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        detected_section, inline_content = identify_section(line)

        if detected_section:
            current_section = detected_section
            sections.setdefault(current_section, [])
            if inline_content:
                sections[current_section].append(inline_content)
            continue

        sections.setdefault(current_section, []).append(line)

    return {
        section: "\n".join(lines)
        for section, lines in sections.items()
    }