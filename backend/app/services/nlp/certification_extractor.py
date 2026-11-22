
def extract_certifications(sections: dict) -> list:

    certification_text = sections.get(
        "certifications",
        ""
    )

    if not certification_text:
        return []

    certifications = []

    for line in certification_text.splitlines():

        line = line.strip()

        if not line:
            continue

        certifications.append({
            "name": line
        })

    return certifications
