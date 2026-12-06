import re
import spacy
from spacy.language import Language

_nlp: Language | None = None

# Common tech keywords spaCy en_core_web_sm frequently mislabels as PERSON
TECH_FALSE_POSITIVES = {
    "python", "java", "javascript", "typescript", "react", "fastapi",
    "mongodb", "postgresql", "mysql", "docker", "kubernetes", "pytorch",
    "tensorflow", "pandas", "numpy", "scikit-learn", "ollama", "linux",
    "git", "github", "linkedin", "aws", "azure", "gcp", "html", "css",
}


def _get_nlp() -> Language:
    global _nlp
    if _nlp is None:
        try:
            # Disable unused components for faster NER inference
            _nlp = spacy.load("en_core_web_sm", disable=["parser", "lemmatizer"])
        except OSError as exc:
            raise RuntimeError(
                "spaCy model 'en_core_web_sm' is not installed. "
                "Run: python -m spacy download en_core_web_sm"
            ) from exc
    return _nlp


def _clean_entity_text(raw: str) -> str:
    return re.sub(r"\s+", " ", raw).strip(" ,|•-–—")


def _infer_candidate_name(text: str, persons: list[str]) -> str | None:
    """Prefer a PERSON entity appearing in the top 5 header lines of the resume."""
    header_block = "\n".join(text.splitlines()[:5]).lower()
    for person in persons:
        if person.lower() in header_block and 2 <= len(person.split()) <= 4:
            return person
    for person in persons:
        if 2 <= len(person.split()) <= 4:
            return person
    return persons[0] if persons else None


def extract_entities(text: str) -> dict:
    if not text or not text.strip():
        return {
            "PERSON": [],
            "ORG": [],
            "GPE": [],
            "DATE": [],
            "OTHER": [],
            "inferred_profile": {
                "full_name": None,
                "location": None,
            },
        }

    nlp = _get_nlp()
    doc = nlp(text[:25000])  # Cap length for predictable latency

    entities: dict[str, list[str]] = {
        "PERSON": [],
        "ORG": [],
        "GPE": [],
        "DATE": [],
        "OTHER": [],
    }

    for ent in doc.ents:
        cleaned = _clean_entity_text(ent.text)
        if len(cleaned) < 2:
            continue

        label = ent.label_ if ent.label_ in entities else "OTHER"

        if label == "PERSON" and cleaned.lower() in TECH_FALSE_POSITIVES:
            continue

        entities[label].append(cleaned)

    for key in entities:
        # Case-insensitive deduplication while preserving first clean casing
        seen: set[str] = set()
        deduped: list[str] = []
        for item in entities[key]:
            norm = item.lower()
            if norm not in seen:
                seen.add(norm)
                deduped.append(item)
        entities[key] = deduped

    entities["inferred_profile"] = {
        "full_name": _infer_candidate_name(text, entities["PERSON"]),
        "location": entities["GPE"][0] if entities["GPE"] else None,
    }

    return entities