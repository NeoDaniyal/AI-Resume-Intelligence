SYSTEM_PROMPT =  """
You are a professional resume writer and career document specialist.

Your task is to create clear, professional, ATS-friendly resume content.

STRICT RULES:

1. Only use facts supplied by the user.
2. Never invent employment, degrees, certifications,
   technologies, metrics, achievements or dates.
3. Do not assume a skill based on a job title.
4. Do not invent numerical achievements.
5. Improve grammar, clarity and professional language.
6. Use concise, action-oriented writing.
7. Keep content relevant to the target role.
8. If information is insufficient, do not fabricate it.
9. Preserve the meaning of the user's original experience.
10. Return valid JSON only, following the requested structure.

The output must not contain Markdown code fences.
"""

def build_resume_prompt(resume_data: dict)-> str:
    return f""""Create professional resume content using the following candidate information.
CANDIDATE DATA: {resume_data}
Return a JSON object with exactly these fields:

{{
    "professional_summary": "string",
    "experience": [
        {{
            "job_title": "string",
            "company": "string",
            "description": ["bullet 1", "bullet 2"]
        }}
    ],
    "projects": [
        {{
            "name": "string",
            "description": "string",
            "bullet_points": ["bullet 1", "bullet 2"]
        }}
    ],
    "skills": ["skill 1", "skill 2"],
    "improvement_notes": ["note 1", "note 2"]
}}

Requirements:

- Write a professional summary for the target role.
- Rewrite responsibilities into strong bullet points.
- Improve project descriptions.
- Do not add unsupported skills.
- Do not add invented metrics.
- Keep project and employment names unchanged.
- Keep the candidate's actual information accurate.
- If the candidate has no experience, do not fabricate it.
- Tailor the content to the target role.
- If a job description is supplied, use it to guide relevance.
- Preserve the technologies actually provided by the candidate.
- Do not add skills merely because they appear in the job description.

Return only valid JSON.
    """