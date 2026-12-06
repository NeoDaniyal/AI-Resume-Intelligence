import re

DATE_RANGE_RE = re.compile(
    r"\b("
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"\s+\d{4}|\d{4}"
    r")\s*[-–—to]+\s*("
    r"Present|Current|Ongoing|"
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"\s+\d{4}|\d{4}"
    r")\b",
    re.IGNORECASE,
)

BULLET_PREFIX_RE = re.compile(r"^[\s•\-\*▪●○◦\d\.\)\]]+")
HEADER_SPLIT_RE = re.compile(r"\s*(?:[|•–—]|\s+at\s+|\s+@\s+)\s*", re.IGNORECASE)


def _is_bullet_line(line: str) -> bool:
    return bool(re.match(r"^[\s]*[•\-\*▪●○◦]", line))


def _parse_header_lines(header_lines: list[str]) -> tuple[str, str]:
    """Extract (title, company) from the non-bullet header lines of a role."""
    cleaned_headers = [
        DATE_RANGE_RE.sub("", h).strip(" ,|-–—()") for h in header_lines
    ]
    cleaned_headers = [h for h in cleaned_headers if h]

    if not cleaned_headers:
        return "Role Title", ""

    first = cleaned_headers[0]
    parts = HEADER_SPLIT_RE.split(first, maxsplit=1)
    if len(parts) == 2:
        return parts[0].strip(), parts[1].strip()

    if len(cleaned_headers) >= 2:
        return first, cleaned_headers[1]

    return first, ""


def extract_experience(text: str) -> list[dict]:
    if not text or not text.strip():
        return []

    raw_lines = [line.strip() for line in text.splitlines() if line.strip()]
    blocks: list[list[str]] = []
    current_block: list[str] = []

    for line in raw_lines:
        has_date = bool(DATE_RANGE_RE.search(line))
        if has_date and current_block:
            # If the previous block only has a single non-bullet title line (e.g., Role on line 1, Company+Date on line 2), merge them
            if len(current_block) == 1 and not _is_bullet_line(current_block[0]):
                current_block.append(line)
                continue
            blocks.append(current_block)
            current_block = [line]
        else:
            current_block.append(line)

    if current_block:
        blocks.append(current_block)

    results: list[dict] = []

    for block in blocks:
        combined_text = "\n".join(block)
        date_match = DATE_RANGE_RE.search(combined_text)
        start_date = date_match.group(1).strip() if date_match else None
        end_date = date_match.group(2).strip() if date_match else None
        dates = [m.group(0).strip() for m in DATE_RANGE_RE.finditer(combined_text)]

        header_lines: list[str] = []
        responsibilities: list[str] = []

        for idx, line in enumerate(block):
            if idx < 2 and not _is_bullet_line(line) and len(line) <= 95:
                header_lines.append(line)
            else:
                cleaned_bullet = BULLET_PREFIX_RE.sub("", line).strip()
                if cleaned_bullet:
                    responsibilities.append(cleaned_bullet)

        title, company = _parse_header_lines(header_lines)
        description = " ".join(responsibilities)

        results.append(
            {
                # Fields compatible with ResumeBuilder.jsx & PDFExperience
                "title": title,
                "job_title": title,
                "company": company,
                "start_date": start_date,
                "end_date": end_date,
                "description": description,
                "responsibilities": responsibilities,
                # Preserved original fields
                "source_text": combined_text,
                "dates": dates,
            }
        )

    return results