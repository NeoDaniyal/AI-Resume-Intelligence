from app.services.resume_builder.prompt_templates import build_resume_prompt, SYSTEM_PROMPT
from app.services.resume_builder.llm_service import generate_with_llm
from app.services.resume_builder.validators import validate_generated_resume

async def generate_resume(resume_data:dict)->dict:
    prompt = build_resume_prompt(resume_data)
    generated_content = await generate_with_llm(system_prompt=SYSTEM_PROMPT, user_prompt=prompt)
    validated_content = validate_generated_resume(generated=generated_content, original=resume_data)

    return {
        "status": "success",
        "target_role": resume_data["target_role"],
        "resume": validated_content
    }