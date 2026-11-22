
import re


DATE_PATTERN = re.compile(
    r"\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|"
    r"Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
    r"Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|"
    r"Nov(?:ember)?|Dec(?:ember)?|"
    r"\d{4})\s*[-–to]+\s*"
    r"(?:Present|Current|"
    r"Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|"
    r"Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
    r"Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|"
    r"Nov(?:ember)?|Dec(?:ember)?|\d{4})",
    re.IGNORECASE
)


def extract_experience(text: str) -> list:

    entries = []
    current_entry = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        has_date = bool(
            DATE_PATTERN.search(line)
        )

        if has_date and current_entry:

            entries.append(current_entry)
            current_entry = []

        current_entry.append(line)

    if current_entry:
        entries.append(current_entry)

    results = []

    for entry in entries:

        combined_text = "\n".join(entry)

        dates = DATE_PATTERN.findall(
            combined_text
        )

        results.append({
            "source_text": combined_text,
            "dates": dates
        })

    return results
