
import re


SECTION_ALIASES = {
    "summary": [
        "summary",
        "professional summary",
        "profile",
        "career objective",
        "objective"
    ],

    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "internship experience"
    ],

    "education": [
        "education",
        "academic background",
        "academic qualifications",
        "qualifications"
    ],

    "skills": [
        "skills",
        "technical skills",
        "core competencies",
        "key skills"
    ],

    "projects": [
        "projects",
        "personal projects",
        "academic projects",
        "project experience"
    ],

    "certifications": [
        "certifications",
        "certificates",
        "licenses"
    ]
}


def identify_section(line: str):

    normalized = line.lower().strip()

    # Remove common heading decorations
    normalized = re.sub(
        r"[:\-|]+$", "", normalized
    ).strip()

    for section, aliases in SECTION_ALIASES.items():

        for alias in aliases:

            if normalized == alias:
                return section

    return None


def extract_sections(text: str) -> dict:

    sections = {}
    current_section = "other"

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        detected_section = identify_section(line)

        if detected_section:
            current_section = detected_section

            sections.setdefault(
                current_section, []
            )

            continue

        sections.setdefault(
            current_section, []
        )

        sections[current_section].append(line)

    return {
        section: "\n".join(lines)
        for section, lines in sections.items()
    }
