import logging
from fastapi import APIRouter, HTTPException
from app.services.resume_builder.schemas import ResumeBuilderRequest
from app.services.resume_builder.resume_generator import generate_resume

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/resume-builder", tags=["AI Resume Builder"])


@router.post("/generate")
async def create_resume(request: ResumeBuilderRequest):
    resume_data = request.model_dump()
    try:
        result = await generate_resume(resume_data)
        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        logger.exception(
            "Resume generation failed for target_role='%s'",
            request.target_role,
        )
        raise HTTPException(
            status_code=502,
            detail="Resume generation service is temporarily unavailable. Ensure local Ollama is running and try again.",
        )