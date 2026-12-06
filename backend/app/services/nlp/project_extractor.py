import re

NUMBERED_TITLE_RE = re.compile(r"^\d+[\.\)\]]\s+")
BULLET_PREFIX_RE = re.compile(r"^[\s•\-\*▪●○◦]+")
TECH_LABEL_RE = re.compile(
    r"(?:tech(?:nologies|\s*stack)?|tools|stack)\s*[:\-]\s*(.+)$",
    re.IGNORECASE,
)


def _is_bullet(line: str) -> bool:
    return bool(re.match(r"^[\s]*[•\-\*▪●○◦]", line))


def _is_project_header(line: str, current_block: list[str]) -> bool:
    if NUMBERED_TITLE_RE.match(line):
        return True
    if _is_bullet(line):
        # Only start a new project on a bullet if we haven't collected any lines yet
        return len(current_block) == 0
    # Standalone short title line (e.g., "Fake News Detection | Python, Scikit-learn")
    # following bullet points of a previous project
    if current_block and _is_bullet(current_block[-1]) and len(line) <= 90 and not line.endswith("."):
        return True
    return False


def _parse_project_block(block: list[str]) -> dict:
    source_text = "\n".join(block)
    first_line = NUMBERED_TITLE_RE.sub("", block[0])
    first_line = BULLET_PREFIX_RE.sub("", first_line).strip()

    # Split title vs tech stack on '|' or ' - ' or ' – '
    header_parts = re.split(r"\s*[|–—]\s*", first_line, maxsplit=1)
    name = header_parts[0].strip()
    raw_tech = header_parts[1].strip() if len(header_parts) > 1 else ""

    achievements: list[str] = []
    for line in block[1:]:
        cleaned = BULLET_PREFIX_RE.sub("", line).strip()
        if not cleaned:
            continue
        tech_match = TECH_LABEL_RE.match(cleaned)
        if tech_match and not raw_tech:
            raw_tech = tech_match.group(1).strip()
        else:
            achievements.append(cleaned)

    # Also check for parenthesized tech stack in title: "Movie Recommender (Python, Streamlit)"
    if not raw_tech:
        paren_match = re.search(r"\(([^()]{3,80})\)$", name)
        if paren_match and "," in paren_match.group(1):
            raw_tech = paren_match.group(1).strip()
            name = name[: paren_match.start()].strip()

    technologies = [
        t.strip() for t in re.split(r"[,;/|]+", raw_tech) if t.strip()
    ]
    tech_stack = ", ".join(technologies)
    description = " ".join(achievements) if achievements else first_line

    return {
        # Fields compatible with ResumeBuilder.jsx & PDFProject
        "name": name or "Project",
        "tech_stack": tech_stack,
        "technologies": technologies,
        "description": description,
        "achievements": achievements,
        # Preserved original field
        "source_text": source_text,
    }


def extract_projects(sections: dict) -> list[dict]:
    project_text = sections.get("projects", "")
    if not project_text or not isinstance(project_text, str):
        return []

    lines = [line.strip() for line in project_text.splitlines() if line.strip()]
    if not lines:
        return []

    blocks: list[list[str]] = []
    current_project: list[str] = []

    for line in lines:
        if _is_project_header(line, current_project) and current_project:
            blocks.append(current_project)
            current_project = []
        current_project.append(line)

    if current_project:
        blocks.append(current_project)

    return [_parse_project_block(block) for block in blocks]