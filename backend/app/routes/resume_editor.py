import traceback
from fastapi import APIRouter, HTTPException
from app.services.resume_editor.schemas import (
    ResumeRewriteRequest,
    ResumeRewriteResponse,
)
from app.services.resume_editor.rewrite_service import (
    rewrite_resume_content,
)

router = APIRouter(prefix="/resume-editor", tags=["Resume Editor"])


@router.post("/rewrite", response_model=ResumeRewriteResponse)
async def rewrite_resume(request: ResumeRewriteRequest):
    try:
        result = await rewrite_resume_content(request)
        return result
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    except Exception as error:
        traceback.print_exc()
        raise HTTPException(
            status_code=502,
            detail=f"Resume rewriting service failed: {type(error).__name__}: {error}",
        )