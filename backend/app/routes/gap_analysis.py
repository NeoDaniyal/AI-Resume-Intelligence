import logging
from datetime import datetime, timezone
from typing import Optional
from bson import ObjectId
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator
from app.database.mongodb import get_database
from app.services.job_matching.job_analyzer import analyze_resume_against_job

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/gap-analysis", tags=["Resume Gap Analysis"])


class JobDescriptionRequest(BaseModel):
    job_description: str = Field(min_length=30, max_length=30000)
    target_role: Optional[str] = Field(default=None, max_length=150)

    @field_validator("job_description")
    @classmethod
    def validate_non_blank_jd(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 30:
            raise ValueError(
                "Job description must contain at least 30 non-whitespace characters."
            )
        return cleaned


@router.post("/{resume_id}")
def analyze_gap(resume_id: str, request: JobDescriptionRequest):
    if not ObjectId.is_valid(resume_id):
        raise HTTPException(status_code=400, detail="Invalid resume ID.")

    db = get_database()
    resume = db.resumes.find_one({"_id": ObjectId(resume_id)})
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")

    resume_text = (resume.get("extracted_text") or "").strip()
    if not resume_text:
        raise HTTPException(
            status_code=400,
            detail="Stored resume has no extracted text available for gap analysis.",
        )

    try:
        result = analyze_resume_against_job(resume_text, request.job_description)
        inserted = db.analysis_results.insert_one(
            {
                "resume_id": ObjectId(resume_id),
                "analysis_type": "job_gap_analysis",
                "target_role": request.target_role.strip() if request.target_role else None,
                "result": result,
                "created_at": datetime.now(timezone.utc),
            }
        )
        return {
            "resume_id": resume_id,
            "analysis_id": str(inserted.inserted_id),
            "analysis": result,
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        logger.exception("Unexpected error during gap analysis for resume_id=%s", resume_id)
        raise HTTPException(status_code=500, detail="Gap analysis failed.")


@router.get("/{resume_id}/history")
def get_gap_analysis_history(resume_id: str, limit: int = 10):
    if not ObjectId.is_valid(resume_id):
        raise HTTPException(status_code=400, detail="Invalid resume ID.")

    db = get_database()
    cursor = (
        db.analysis_results.find(
            {
                "resume_id": ObjectId(resume_id),
                "analysis_type": "job_gap_analysis",
            }
        )
        .sort("created_at", -1)
        .limit(max(1, min(limit, 50)))
    )

    history = [
        {
            "analysis_id": str(doc["_id"]),
            "target_role": doc.get("target_role"),
            "created_at": doc["created_at"].isoformat() if doc.get("created_at") else None,
            "analysis": doc.get("result", {}),
        }
        for doc in cursor
    ]

    return {
        "resume_id": resume_id,
        "count": len(history),
        "history": history,
    }