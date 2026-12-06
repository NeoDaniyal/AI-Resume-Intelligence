import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(
    r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?"
    r"(?:\(?\d{2,4}\)?[-.\s]?)?"
    r"\d{3,5}[-.\s]?\d{4,5}(?!\w)"
)
LINKEDIN_RE = re.compile(
    r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_.-]+/?",
    re.IGNORECASE,
)
GITHUB_RE = re.compile(
    r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9_.-]+/?",
    re.IGNORECASE,
)
PORTFOLIO_RE = re.compile(
    r"https?://(?!(?:www\.)?(?:linkedin\.com|github\.com|google\.com|gmail\.com))[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?:/[^\s,;|)]*)?",
    re.IGNORECASE,
)


def _filter_valid_phones(candidates: list[str]) -> list[str]:
    valid: list[str] = []
    seen_digits: set[str] = set()
    for raw in candidates:
        cleaned = raw.strip()
        digits = re.sub(r"\D", "", cleaned)
        # Filter out year ranges like '2023-2026' (8 digits) and require 10-15 digits
        if 10 <= len(digits) <= 15 and digits not in seen_digits:
            seen_digits.add(digits)
            valid.append(cleaned)
    return valid


def _clean_urls(urls: list[str]) -> list[str]:
    cleaned: list[str] = []
    seen: set[str] = set()
    for url in urls:
        norm = url.rstrip("/").strip()
        key = norm.lower()
        if key not in seen:
            seen.add(key)
            cleaned.append(norm)
    return cleaned


def extract_contact_info(text: str) -> dict:
    if not text:
        return {
            "emails": [],
            "phones": [],
            "linkedin": [],
            "github": [],
            "portfolio": [],
            "primary": {
                "email": None,
                "phone": None,
                "linkedin": None,
                "github": None,
                "portfolio": None,
            },
        }

    emails = list(dict.fromkeys(EMAIL_RE.findall(text)))
    phones = _filter_valid_phones(PHONE_RE.findall(text))
    linkedin = _clean_urls(LINKEDIN_RE.findall(text))
    github = _clean_urls(GITHUB_RE.findall(text))
    portfolio = _clean_urls(PORTFOLIO_RE.findall(text))

    return {
        "emails": emails,
        "phones": phones,
        "linkedin": linkedin,
        "github": github,
        "portfolio": portfolio,
        "primary": {
            "email": emails[0] if emails else None,
            "phone": phones[0] if phones else None,
            "linkedin": linkedin[0] if linkedin else None,
            "github": github[0] if github else None,
            "portfolio": portfolio[0] if portfolio else None,
        },
    }