import re

DEGREE_PATTERN = re.compile(
    r"\b(?:"
    r"b\.?\s*tech|b\.?\s*e\.?|b\.?\s*sc|b\.?\s*c\.?\s*a|b\.?\s*com|b\.?\s*a\.?|"
    r"m\.?\s*tech|m\.?\s*e\.?|m\.?\s*sc|m\.?\s*c\.?\s*a|m\.?\s*b\.?\s*a|m\.?\s*s\.?|"
    r"ph\.?\s*d|bachelor(?:'s)?|master(?:'s)?|doctorate|diploma"
    r")\b",
    re.IGNORECASE,
)

INSTITUTION_PATTERN = re.compile(
    r"\b(?:university|college|institute|school|academy|polytechnic|iit|nit|iiit|bits)\b",
    re.IGNORECASE,
)

DATE_RANGE_PATTERN = re.compile(
    r"\b((?:19|20)\d{2})\s*(?:[-–—to]+\s*((?:19|20)\d{2}|present|expected|ongoing))?\b",
    re.IGNORECASE,
)

GRADE_PATTERN = re.compile(
    r"\b(?:cgpa|gpa|grade|percentage|marks)?\s*[:\-]?\s*"
    r"(\d{1,2}(?:\.\d{1,2})?\s*(?:/\s*(?:10|4)(?:\.0)?|\s*%|\s*cgpa|\s*gpa))\b",
    re.IGNORECASE,
)


def _extract_institution(degree_line: str, followup_lines: list[str]) -> str | None:
    # 1. Check if institution is on the same line after a separator (e.g., "B.Tech CS | Pune University")
    parts = re.split(r"\s*[|–—]\s*|\s+from\s+|\s+at\s+", degree_line, maxsplit=1)
    if len(parts) > 1 and INSTITUTION_PATTERN.search(parts[1]):
        cleaned = DATE_RANGE_PATTERN.sub("", parts[1]).strip(" ,|-–—")
        if cleaned:
            return cleaned

    # 2. Check subsequent lines for institution keywords
    for line in followup_lines:
        if INSTITUTION_PATTERN.search(line):
            cleaned = DATE_RANGE_PATTERN.sub("", line)
            cleaned = GRADE_PATTERN.sub("", cleaned).strip(" ,|-–—")
            if cleaned:
                return cleaned

    # 3. Fallback: first non-date, non-grade line right below the degree
    for line in followup_lines:
        stripped = DATE_RANGE_PATTERN.sub("", line)
        stripped = GRADE_PATTERN.sub("", stripped).strip(" ,|-–—")
        if len(stripped) >= 4:
            return stripped

    return None


def extract_education(text: str) -> list[dict]:
    if not text or not text.strip():
        return []

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    education_entries: list[dict] = []

    for index, line in enumerate(lines):
        if not DEGREE_PATTERN.search(line):
            continue

        followup_lines: list[str] = []
        for next_line in lines[index + 1 : index + 3]:
            if DEGREE_PATTERN.search(next_line):
                break
            followup_lines.append(next_line)

        combined = "\n".join([line, *followup_lines])

        # Extract dates
        raw_dates = [m.group(0).strip() for m in DATE_RANGE_PATTERN.finditer(combined)]
        date_match = DATE_RANGE_PATTERN.search(combined)
        start_date = date_match.group(1) if date_match else None
        end_date = (
            (date_match.group(2) or date_match.group(1))
            if date_match
            else None
        )
        year = end_date or start_date or ""

        # Extract grade/CGPA if present
        grade_match = GRADE_PATTERN.search(combined)
        grade = grade_match.group(1).strip() if grade_match else None

        # Clean degree title (strip trailing dates or "| Institution")
        clean_degree = re.split(r"\s*[|–—]\s*", line, maxsplit=1)[0]
        clean_degree = DATE_RANGE_PATTERN.sub("", clean_degree).strip(" ,|-–—")

        institution = _extract_institution(line, followup_lines)

        education_entries.append(
            {
                "degree": clean_degree or line,
                "institution": institution,
                "start_date": start_date,
                "end_date": end_date,
                "year": year,
                "grade": grade,
                "dates": raw_dates,
            }
        )

    return education_entries