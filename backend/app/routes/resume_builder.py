import traceback
from fastapi import APIRouter, HTTPException
from app.services.resume_builder.schemas import ResumeBuilderRequest
from app.services.resume_builder.resume_generator import generate_resume

router = APIRouter(prefix="/resume-builder", tags=["AI Resume Builder"])

@router.post("/generate")
async def create_resume(request: ResumeBuilderRequest):
    resume_data = request.model_dump()
    try:
        result = await generate_resume(resume_data)
        return result
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    except Exception as error:
        traceback.print_exc()
        raise HTTPException(
            status_code=502,
            detail=f"Resume generation failed: {type(error).__name__}: {error}"
        )