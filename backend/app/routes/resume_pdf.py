import logging
import re
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from app.services.resume_pdf.schemas import ResumePDFRequest
from app.services.resume_pdf.pdf_generator import generate_resume_pdf
from app.services.resume_pdf.template_config import list_templates

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from app.services.resume_pdf.schemas import CustomResumePDFRequest, ResumePDFRequest
from app.services.resume_pdf.pdf_generator import generate_resume_pdf
from app.services.resume_pdf.vision_template_extractor import extract_layout_from_image
from app.services.resume_pdf.custom_pdf_generator import generate_custom_resume_pdf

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

ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB


@router.post("/analyze-template")
async def analyze_custom_template(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Upload a PNG, JPG, or WEBP image.")
    image_bytes = await file.read()
    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=400, detail="Image size must be under 5 MB.")
    try:
        layout_config = await extract_layout_from_image(image_bytes)
        return {"layout": layout_config.model_dump()}
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Vision template extraction failed (ensure Ollama vision model is running): {exc}",
        )


@router.post("/export-custom")
async def export_custom_resume_pdf(request: CustomResumePDFRequest):
    pdf_buffer = generate_custom_resume_pdf(request)
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="custom_resume.pdf"'},
    )