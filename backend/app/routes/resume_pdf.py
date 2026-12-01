from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app.services.resume_pdf.schemas import ResumePDFRequest
from app.services.resume_pdf.pdf_generator import generate_resume_pdf

router = APIRouter(prefix="/resume-pdf", tags=["Resume PDF Export"])

@router.post("/export")
async def export_resume_pdf(request: ResumePDFRequest):
    pdf_buffer = generate_resume_pdf(request)

    filename = "professional_resume.pdf"
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )