from app.services.nlp.section_extractor import extract_sections
from app.services.nlp.skills_extractor import extract_skills
from app.services.nlp.entity_extractor import extract_entities
from app.services.nlp.contact_extractor import extract_contact_info
from app.services.nlp.education_extractor import extract_education
from app.services.nlp.experience_extractor import extract_experience
from app.services.nlp.project_extractor import extract_projects
from app.services.nlp.certification_extractor import extract_certifications
from app.services.nlp.skill_taxonomy import categorize_skills
from app.services.nlp.schemas import (
    ContactInfo,
    StructuredResume,
    Education,
    Experience,
    Project,
    Certification,
)


def extract_structured_resume(text: str) -> dict:
    if not text or not text.strip():
        raise ValueError("Resume text cannot be empty.")

    # 1. Identify resume sections
    sections = extract_sections(text)

    # 2. Extract contact information & entities
    raw_contact = extract_contact_info(text)
    entities = extract_entities(text)
    inferred = entities.get("inferred_profile", {})

    contact_info = ContactInfo(
        name=inferred.get("full_name")
        or (entities["PERSON"][0] if entities.get("PERSON") else None),
        location=inferred.get("location")
        or (entities["GPE"][0] if entities.get("GPE") else None),
        emails=raw_contact.get("emails", []),
        phones=raw_contact.get("phones", []),
        linkedin=raw_contact.get("linkedin", []),
        github=raw_contact.get("github", []),
        portfolio=raw_contact.get("portfolio", []),
    )

    # 3. Extract and categorize skills
    skills = extract_skills(text)
    categorized_skills = categorize_skills(skills)

    # 4. Extract education (fallback to full text if no Education heading was detected)
    education_source = sections.get("education") or text
    education = extract_education(education_source)

    # 5. Extract experience, projects, and certifications
    experience = extract_experience(sections.get("experience", ""))
    projects = extract_projects(sections)
    certifications = extract_certifications(sections)

    # 6. Validate structured data
    structured_resume = StructuredResume(
        contact=contact_info,
        professional_summary=sections.get("summary", "").strip(),
        skills=categorized_skills,
        education=[Education(**item) for item in education],
        experience=[Experience(**item) for item in experience],
        projects=[Project(**item) for item in projects],
        certifications=[Certification(**item) for item in certifications],
    )

    output = structured_resume.model_dump()
    output["flat_skills"] = skills
    output["builder_payload"] = structured_resume.to_builder_payload()
    return output