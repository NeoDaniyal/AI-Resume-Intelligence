import re
import unicodedata


def clean_resume_text(text: str) -> str:
    if not text:
        return ""

    # 1. Normalize Unicode ligatures (e.g., ﬁ -> fi) and compatibility characters
    text = unicodedata.normalize("NFKC", text)

    # 2. Strip null bytes and invisible zero-width formatting characters
    text = re.sub(r"[\x00\u200b\u200c\u200d\ufeff]", "", text)

    # 3. Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # 4. Normalize uncommon PDF/Word bullet symbols to a standard bullet
    text = re.sub(r"^[\s]*[•●▪◦‣▸►]\s*", "• ", text, flags=re.MULTILINE)

    # 5. Rejoin words split across line breaks by soft/wrap hyphens (e.g., "develop-\nment")
    text = re.sub(r"([A-Za-z])-\n([a-z])", r"\1\2", text)

    # 6. Collapse horizontal whitespace and trim each line individually
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    text = "\n".join(lines)

    # 7. Collapse 3+ consecutive newlines into a single paragraph break
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()