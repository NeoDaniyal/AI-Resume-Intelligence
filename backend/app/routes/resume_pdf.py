import logging
import re
from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from app.services.resume_pdf.schemas import ResumePDFRequest
from app.services.resume_pdf.pdf_generator import generate_resume_pdf
from app.services.resume_pdf.template_config import list_templates

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/resume-pdf", tags=["Resume PDF Export"])


def _build_safe_filename(full_name: str, template: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", full_name.strip()).strip("_")
    base_name = cleaned[:60] if cleaned else "professional"
    return f"{base_name}_{template}_resume.pdf"


@router.get("/templates")
def get_available_templates():
    return {"templates": list_templates()}


@router.post("/export")
async def export_resume_pdf(request: ResumePDFRequest):
    try:
        pdf_buffer = await run_in_threadpool(generate_resume_pdf, request)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        logger.exception(
            "PDF generation failed for template='%s'",
            request.template,
        )
        raise HTTPException(
            status_code=500,
            detail="Failed to generate resume PDF.",
        )

    filename = _build_safe_filename(request.personal_info.full_name, request.template)
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Access-Control-Expose-Headers": "Content-Disposition",
        },
    )