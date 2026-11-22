import re

def extract_contact_info(text: str) -> dict:
    email_pattern = (r"[A-Za-z0-9._%%+-]+"
                     r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

    emails = re.findall(email_pattern, text)
    phone_pattern = (
        r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?"
        r"(?:\(?\d{3}\)?[-.\s]?)?"
        r"\d{3,5}[-.\s]?\d{4}"
        r"(?!\w)"
    )
    phones = re.findall(phone_pattern, text)

    linkedIn_pattern = (
        r"(?:https?://)?(?:www\.)?"
        r"linkedin\.com/in/[A-Za-z0-9_-]+"
    )

    linkedin = re.findall(linkedIn_pattern, text, re.IGNORECASE)

    github_pattern = (
        r"(?:https?://)?(?:www\.)?"
        r"github\.com/[A-Za-z0-9_-]+"
    )
    github = re.findall(github_pattern, text, re.IGNORECASE)

    return {
        "emails": list(dict.fromkeys(emails)),
        "phones": list(dict.fromkeys(phones)),
        "linkedin": list(dict.fromkeys(linkedin)),\
        "github": list(dict.fromkeys(github))
    }