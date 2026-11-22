
from app.services.nlp.preprocessing import preprocess_resume
from app.services.nlp.section_extractor import extract_sections
from app.services.nlp.skills_extractor import extract_skills
from app.services.nlp.entity_extractor import extract_entities


def analyze_resume(text: str) -> dict:

    # 1. NLP preprocessing
    processed = preprocess_resume(text)

    # 2. Section identification
    sections = extract_sections(text)

    # 3. Skills extraction
    skills = extract_skills(text)

    # 4. Named Entity Recognition
    entities = extract_entities(text)

    # 5. Generate structured output
    result = {
        "skills": skills,
        "sections": sections,
        "entities": entities,
        "preprocessing": {
            "token_count": len(processed["tokens"]),
            "filtered_token_count": len(
                processed["filtered_tokens"]
            ),
            "lemmatized_tokens": processed[
                "lemmatized_tokens"
            ]
        }
    }

    return result