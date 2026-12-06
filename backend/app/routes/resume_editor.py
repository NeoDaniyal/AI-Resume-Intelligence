import logging
from fastapi import APIRouter, HTTPException
from app.services.resume_editor.schemas import (
    ResumeRewriteRequest,
    ResumeRewriteResponse,
)
from app.services.resume_editor.rewrite_service import (
    rewrite_resume_content,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/resume-editor", tags=["Resume Editor"])


@router.post("/rewrite", response_model=ResumeRewriteResponse)
async def rewrite_resume(request: ResumeRewriteRequest):
    try:
        result = await rewrite_resume_content(request)
        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        logger.exception(
            "Resume rewriting failed for style='%s', target_role='%s'",
            request.style,
            request.target_role,
        )
        raise HTTPException(
            status_code=502,
            detail="Resume rewriting service is temporarily unavailable. Ensure local Ollama is running and try again.",
        )