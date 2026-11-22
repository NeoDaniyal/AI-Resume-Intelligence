from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from bson import ObjectId
from app.database.mongodb import get_database
from app.services.job_matching.job_analyzer import analyze_resume_against_job

router = APIRouter(prefix="/gap-analysis", tags=["Resume Gap Analysis"])

class JobDescriptionRequest(BaseModel):
    job_description: str = Field(min_length=30, max_length=30000)

@router.post("/{resume_id}")
def analyze_gap(resume_id: str, request: JobDescriptionRequest):
    if not ObjectId.is_valid(resume_id):
        raise HTTPException(status_code=400, detail="Invalid resume ID.")
    db = get_database()
    resume = db.resumes.find_one({"_id": ObjectId(resume_id)})
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    resume_text = resume.get("extracted_text", "")
    try:
        result = analyze_resume_against_job(resume_text, request.job_description)
        db.analysis_results.insert_one({
            "resume_id": ObjectId(resume_id),
            "analysis_type": "job_gap_analysis",
            "result": result,
        })
        return{
            "resume_id": resume_id,
            "analysis": result
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(status_code=500, detail="Gap analysis failed.")
