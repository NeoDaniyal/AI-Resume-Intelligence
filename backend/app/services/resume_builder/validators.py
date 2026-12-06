import re
from typing import Optional
from pydantic import BaseModel, Field


def _norm(value: str | None) -> str:
    return re.sub(r"\s+", " ", (value or "")).strip().lower()


class GenerateExperience(BaseModel):
    job_title: str
    company: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: list[str] = Field(default_factory=list)


class GenerateProject(BaseModel):
    name: str
    technologies: list[str] = Field(default_factory=list)
    description: str = ""
    bullet_points: list[str] = Field(default_factory=list)


class GenerateResume(BaseModel):
    professional_summary: str
    experience: list[GenerateExperience] = Field(default_factory=list)
    projects: list[GenerateProject] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    improvement_notes: list[str] = Field(default_factory=list)


def validate_generated_resume(generated: dict, original: dict) -> dict:
    validated = GenerateResume(**generated)

    # 1. Verify experience count and preserve exact original metadata (company, title, dates)
    original_experience = original.get("experience", [])
    generated_experience = validated.experience
    if len(original_experience) != len(generated_experience):
        raise ValueError(
            f"Generated employment records ({len(generated_experience)}) "
            f"do not match original records ({len(original_experience)})."
        )

    for orig_item, gen_item in zip(original_experience, generated_experience):
        if _norm(orig_item.get("company")) != _norm(gen_item.company):
            raise ValueError(
                f"AI changed company name from '{orig_item.get('company')}' to '{gen_item.company}'."
            )
        if _norm(orig_item.get("job_title")) != _norm(gen_item.job_title):
            raise ValueError(
                f"AI changed job title from '{orig_item.get('job_title')}' to '{gen_item.job_title}'."
            )
        # Lock exact canonical strings & dates from original input
        gen_item.company = orig_item["company"].strip()
        gen_item.job_title = orig_item["job_title"].strip()
        gen_item.start_date = orig_item.get("start_date") or gen_item.start_date
        gen_item.end_date = orig_item.get("end_date") or gen_item.end_date

    # 2. Verify project count and preserve exact original project names & technologies
    original_projects = original.get("projects", [])
    generated_projects = validated.projects
    if len(original_projects) != len(generated_projects):
        raise ValueError(
            f"Generated project records ({len(generated_projects)}) "
            f"do not match original records ({len(original_projects)})."
        )

    for orig_item, gen_item in zip(original_projects, generated_projects):
        if _norm(orig_item.get("name")) != _norm(gen_item.name):
            raise ValueError(
                f"AI changed project name from '{orig_item.get('name')}' to '{gen_item.name}'."
            )
        gen_item.name = orig_item["name"].strip()
        if orig_item.get("technologies"):
            gen_item.technologies = list(orig_item["technologies"])

    # 3. Enforce strict skill allowlist (explicit skills + project technologies)
    allowed_skill_map: dict[str, str] = {}
    for skill in original.get("skills", []):
        if skill and skill.strip():
            allowed_skill_map[_norm(skill)] = skill.strip()
    for proj in original_projects:
        for tech in proj.get("technologies", []):
            if tech and tech.strip():
                allowed_skill_map.setdefault(_norm(tech), tech.strip())

    verified_skills: list[str] = []
    pruned_skills: list[str] = []
    seen_skills: set[str] = set()

    for skill in validated.skills:
        key = _norm(skill)
        if not key or key in seen_skills:
            continue
        seen_skills.add(key)
        if key in allowed_skill_map:
            verified_skills.append(allowed_skill_map[key])
        else:
            pruned_skills.append(skill.strip())

    # Guarantee no supplied candidate skills are accidentally dropped by the LLM
    for key, canonical in allowed_skill_map.items():
        if key not in seen_skills and canonical in [s.strip() for s in original.get("skills", [])]:
            verified_skills.append(canonical)

    validated.skills = verified_skills
    if pruned_skills:
        validated.improvement_notes.append(
            f"Filtered unverified skills not present in your input: {', '.join(pruned_skills)}."
        )

    return validated.model_dump()