from pydantic import BaseModel, Field


class GenerateExperience(BaseModel):
    job_title: str
    company: str
    description: list[str] = Field(default_factory=list)


class GenerateProject(BaseModel):
    name: str
    description: str
    bullet_points: list[str] = Field(default_factory=list)


class GenerateResume(BaseModel):
    professional_summary: str
    experience: list[GenerateExperience] = Field(default_factory=list)
    projects: list[GenerateProject] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    improvement_notes: list[str] = Field(default_factory=list)


def validate_generated_resume(generated: dict, original: dict) -> dict:
    validated = GenerateResume(**generated)

    original_experience = original.get("experience", [])
    generated_experience = validated.experience
    if len(original_experience) != len(generated_experience):
        raise ValueError(
            "Generated employment records do not match the original records."
        )

    for original_item, generated_item in zip(original_experience, generated_experience):
        if original_item["company"] != generated_item.company:
            raise ValueError("AI changed the company name.")
        if original_item["job_title"] != generated_item.job_title:
            raise ValueError("AI changed the job title.")

    original_projects = original.get("projects", [])
    generated_projects = validated.projects
    if len(original_projects) != len(generated_projects):
        raise ValueError(
            "Generated project records do not match the original records."
        )

    for original_item, generated_item in zip(original_projects, generated_projects):
        if original_item["name"] != generated_item.name:
            raise ValueError("AI changed a project name.")

    allowed_skills = {
        skill.lower().strip() for skill in original.get("skills", [])
    }
    generated_skills = {
        skill.lower().strip() for skill in validated.skills
    }
    unsupported_skills = generated_skills - allowed_skills
    if unsupported_skills:
        raise ValueError(
            "AI generated unsupported skills: "
            + ", ".join(sorted(unsupported_skills))
        )

    return validated.model_dump()