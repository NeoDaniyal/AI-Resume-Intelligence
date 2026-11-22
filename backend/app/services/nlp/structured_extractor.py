
from app.services.nlp.section_extractor import (
    extract_sections
)

from app.services.nlp.skills_extractor import (
    extract_skills
)

from app.services.nlp.entity_extractor import (
    extract_entities
)

from app.services.nlp.contact_extractor import (
    extract_contact_info
)

from app.services.nlp.education_extractor import (
    extract_education
)

from app.services.nlp.experience_extractor import (
    extract_experience
)

from app.services.nlp.project_extractor import (
    extract_projects
)

from app.services.nlp.certification_extractor import (
    extract_certifications
)

from app.services.nlp.skill_taxonomy import (
    categorize_skills
)

from app.services.nlp.schemas import (
    ContactInfo,
    StructuredResume,
    Education,
    Experience,
    Project,
    Certification
)


def extract_structured_resume(text: str) -> dict:

    # 1. Identify resume sections
    sections = extract_sections(text)

    # 2. Extract contact information
    contact_data = extract_contact_info(text)

    # 3. Extract entities
    entities = extract_entities(text)

    # Use NER as a candidate name, not guaranteed truth
    contact_data["name"] = (
        entities["PERSON"][0]
        if entities["PERSON"]
        else None
    )

    # 4. Extract skills
    skills = extract_skills(text)

    categorized_skills = categorize_skills(
        skills
    )

    # 5. Extract education
    education = extract_education(
        sections.get("education", "")
    )

    # 6. Extract experience
    experience = extract_experience(
        sections.get("experience", "")
    )

    # 7. Extract projects
    projects = extract_projects(sections)

    # 8. Extract certifications
    certifications = extract_certifications(
        sections
    )

    # 9. Validate structured data
    structured_resume = StructuredResume(
        contact=ContactInfo(**contact_data),
        skills=categorized_skills,
        education=[
            Education(**item)
            for item in education
        ],
        experience=[
            Experience(**item)
            for item in experience
        ],
        projects=[
            Project(**item)
            for item in projects
        ],
        certifications=[
            Certification(**item)
            for item in certifications
        ]
    )

    return structured_resume.model_dump()
