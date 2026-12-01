from app.services.resume_builder.llm_service import generate_with_llm
from app.services.resume_editor.prompt_templates import SYSTEM_PROMPT, build_rewrite_prompt
from app.services.resume_editor.validators import validate_rewrite
from app.services.resume_editor.schemas import ResumeRewriteResponse, ResumeRewriteRequest

async def rewrite_resume_content(request: ResumeRewriteRequest)-> ResumeRewriteResponse:
    user_prompt = build_rewrite_prompt(
        text=request.text,
        style=request.style,
        section=request.section,
        target_role=request.target_role,
        job_description=request.job_description,
        number_of_variants=request.number_of_variants,
    )
    result = await generate_with_llm(system_prompt=SYSTEM_PROMPT, user_prompt=user_prompt)
    validated_result = validate_rewrite(original_text=request.text, result=result, style=request.style)
    return validated_result