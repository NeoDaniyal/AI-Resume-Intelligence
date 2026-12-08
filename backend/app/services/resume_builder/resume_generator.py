import asyncio
import logging
from app.services.resume_builder.llm_service import generate_with_llm

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """
You are an expert technical resume writer.
Given the candidate's target role, skills, experience, and projects, return ONLY valid JSON with this exact schema:
{
  "professional_summary": "A concise, impact-driven 3-sentence professional summary tailored to the target role.",
  "skills": ["Skill 1", "Skill 2", "Skill 3"]
}
Do not invent employers, degrees, or fake metrics. Return valid JSON only.
"""


def _build_fallback_resume(resume_data) -> dict:
    """Instant deterministic fallback if local Ollama is slow or unavailable."""
    role = getattr(resume_data, "target_role", None) or "Software & Data Professional"
    skills = list(getattr(resume_data, "skills", None) or [])
    experience = getattr(resume_data, "experience", None) or []
    projects = getattr(resume_data, "projects", None) or []

    top_skills = ", ".join(skills[:6]) if skills else "Python, data analysis, and modern software engineering"
    highlights = []
    if experience:
        first_exp = experience[0]
        title = getattr(first_exp, "job_title", "") or "Engineer"
        company = getattr(first_exp, "company", "")
        highlights.append(f"hands-on experience as {title}" + (f" at {company}" if company else ""))
    if projects:
        proj_names = [getattr(p, "name", "") for p in projects[:2] if getattr(p, "name", "")]
        if proj_names:
            highlights.append(f"proven delivery on projects including {' and '.join(proj_names)}")

    detail_clause = f" with {' and '.join(highlights)}" if highlights else ""
    summary = (
        f"Results-oriented {role} skilled in {top_skills}{detail_clause}. "
        f"Experienced in designing, building, and evaluating end-to-end technical solutions with clean, maintainable architectures. "
        f"Focused on delivering measurable business and engineering impact."
    )

    return {
        "professional_summary": summary,
        "skills": skills,
        "experience": [exp.model_dump() if hasattr(exp, "model_dump") else exp for exp in experience],
        "projects": [proj.model_dump() if hasattr(proj, "model_dump") else proj for proj in projects],
    }


async def generate_resume(resume_data) -> dict:
    role = getattr(resume_data, "target_role", "Data Scientist")
    skills = getattr(resume_data, "skills", []) or []
    experience = getattr(resume_data, "experience", []) or []
    projects = getattr(resume_data, "projects", []) or []

    exp_lines = [
        f"- {getattr(e, 'job_title', '')} at {getattr(e, 'company', '')}: {'; '.join(getattr(e, 'responsibilities', [])[:2])}"
        for e in experience[:3]
    ]
    proj_lines = [
        f"- {getattr(p, 'name', '')} ({', '.join(getattr(p, 'technologies', [])[:4])}): {getattr(p, 'description', '')[:140]}"
        for p in projects[:3]
    ]

    user_prompt = (
        f"Target Role: {role}\n"
        f"Skills: {', '.join(skills[:15])}\n"
        f"Experience:\n" + ("\n".join(exp_lines) or "None provided") + "\n"
        f"Projects:\n" + ("\n".join(proj_lines) or "None provided")
    )

    try:
        generated = await asyncio.wait_for(
            generate_with_llm(
                system_prompt=SYSTEM_PROMPT,
                user_prompt=user_prompt,
                temperature=0.3,
                num_predict=350,
            ),
            timeout=38.0,
        )
        fallback = _build_fallback_resume(resume_data)
        return {
            "professional_summary": generated.get("professional_summary") or fallback["professional_summary"],
            "skills": generated.get("skills") if isinstance(generated.get("skills"), list) and generated["skills"] else fallback["skills"],
            "experience": fallback["experience"],
            "projects": fallback["projects"],
        }
    except Exception as exc:
        logger.warning(f"Falling back to deterministic resume synthesis ({exc})")
        return _build_fallback_resume(resume_data)