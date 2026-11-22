
import re


DEGREE_KEYWORDS = [
    "b.tech", "b.e.", "b.sc", "bca", "b.com",
    "m.tech", "m.sc", "mca", "mba", "phd",
    "bachelor", "master", "doctorate"
]

DATE_PATTERN = re.compile(
    r"\b(?:19|20)\d{2}\b"
    r"(?:\s*[-–]\s*(?:19|20)\d{2})?\b"
)


def extract_education(text: str) -> list:

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    education_entries = []

    for index, line in enumerate(lines):

        normalized = line.lower()

        degree_found = any(
            degree in normalized
            for degree in DEGREE_KEYWORDS
        )

        if not degree_found:
            continue

        associated_lines = [line]

        # Check the next two lines for institution
        # or academic date information.
        for next_line in lines[index + 1:index + 3]:

            if any(
                degree in next_line.lower()
                for degree in DEGREE_KEYWORDS
            ):
                break

            associated_lines.append(next_line)

        combined = "\n".join(associated_lines)

        dates = DATE_PATTERN.findall(combined)

        education_entries.append({
            "degree": line,
            "institution": None,
            "dates": dates
        })

    return education_entries
