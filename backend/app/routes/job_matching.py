from fastapi import APIRouter, HTTPException
from bson import ObjectId
from app.database.collections import get_database
from app.ml.semantics.semantic_matcher import match_jobs

router = APIRouter(
    prefix="/job-matching",
    tags=["Job Matching"]
)


@router.post("/{resume_id}")
def match_resume_with_jobs(resume_id: str):

    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID."
        )

    db = get_database()

    resume = db.resumes.find_one({
        "_id": ObjectId(resume_id)
    })

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found."
        )

    resume_text = resume.get("extracted_text", "")

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume text is empty."
        )

    try:
        results = match_jobs(resume_text)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Job matching failed."
        )

    return {
        "resume_id": resume_id,
        "matches": results
    }