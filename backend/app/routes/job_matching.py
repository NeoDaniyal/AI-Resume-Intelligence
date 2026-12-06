import logging
from datetime import datetime, timezone
from bson import ObjectId
from fastapi import APIRouter, HTTPException, Query
from app.database.collections import get_database
from app.ml.semantics.semantic_matcher import match_jobs

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/job-matching",
    tags=["Job Matching"],
)


@router.post("/{resume_id}")
def match_resume_with_jobs(
    resume_id: str,
    top_k: int = Query(default=5, ge=1, le=20),
):
    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID.",
        )

    db = get_database()
    resume = db.resumes.find_one({"_id": ObjectId(resume_id)})
    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found.",
        )

    resume_text = (resume.get("extracted_text") or "").strip()
    if not resume_text:
        raise HTTPException(
            status_code=400,
            detail="Resume text is empty.",
        )

    try:
        try:
            results = match_jobs(resume_text, top_k=top_k)
        except TypeError:
            # Fallback if match_jobs signature accepts only resume_text
            results = match_jobs(resume_text)[:top_k]

        inserted = db.analysis_results.insert_one(
            {
                "resume_id": ObjectId(resume_id),
                "analysis_type": "job_matching",
                "result": results,
                "created_at": datetime.now(timezone.utc),
            }
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        logger.exception("Job matching failed for resume_id=%s", resume_id)
        raise HTTPException(
            status_code=500,
            detail="Job matching failed.",
        )

    return {
        "resume_id": resume_id,
        "analysis_id": str(inserted.inserted_id),
        "matches": results,
    }


@router.get("/{resume_id}/history")
def get_job_matching_history(resume_id: str, limit: int = Query(default=10, ge=1, le=50)):
    if not ObjectId.is_valid(resume_id):
        raise HTTPException(status_code=400, detail="Invalid resume ID.")

    db = get_database()
    cursor = (
        db.analysis_results.find(
            {
                "resume_id": ObjectId(resume_id),
                "analysis_type": "job_matching",
            }
        )
        .sort("created_at", -1)
        .limit(limit)
    )

    history = [
        {
            "analysis_id": str(doc["_id"]),
            "created_at": doc["created_at"].isoformat() if doc.get("created_at") else None,
            "matches": doc.get("result", []),
        }
        for doc in cursor
    ]

    return {
        "resume_id": resume_id,
        "count": len(history),
        "history": history,
    }