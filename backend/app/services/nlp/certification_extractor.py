import re

BULLET_PREFIX_RE = re.compile(r"^[\s•\-\*▪●○◦\d\.\)\]]+")
YEAR_RE = re.compile(r"\b(19\d{2}|20\d{2})\b")
ISSUER_SPLIT_RE = re.compile(r"\s+(?:[-–—|]|by|from)\s+", re.IGNORECASE)


def _clean_cert_line(raw: str) -> str:
    cleaned = BULLET_PREFIX_RE.sub("", raw).strip()
    return re.sub(r"\s+", " ", cleaned)


def extract_certifications(sections: dict) -> list[dict]:
    """
    Extract structured certification entries (name, optional issuer, optional year)
    from parsed resume sections.
    """
    certification_text = sections.get("certifications", "")
    if not certification_text or not isinstance(certification_text, str):
        return []

    certifications: list[dict] = []
    seen: set[str] = set()

    for raw_line in certification_text.splitlines():
        line = _clean_cert_line(raw_line)
        if not line or len(line) < 3:
            continue

        dedup_key = line.lower()
        if dedup_key in seen:
            continue
        seen.add(dedup_key)

        year_match = YEAR_RE.search(line)
        year = year_match.group(1) if year_match else None

        # Remove trailing parenthesized year before splitting name vs issuer
        base_text = re.sub(r"\s*\((?:19\d{2}|20\d{2})\)\s*$", "", line).strip()
        parts = ISSUER_SPLIT_RE.split(base_text, maxsplit=1)

        name = parts[0].strip()
        issuer = parts[1].strip() if len(parts) > 1 else None

        entry: dict = {"name": name}
        if issuer:
            entry["issuer"] = issuer
        if year:
            entry["year"] = year

        certifications.append(entry)

    return certifications


def extract_certification_names(sections: dict) -> list[str]:
    """Return flat string names compatible with ResumeBuilder & ResumePDFRequest."""
    return [item["name"] for item in extract_certifications(sections)]