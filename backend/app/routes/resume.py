import logging
from datetime import datetime, timezone
from bson import ObjectId
from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from app.database.mongodb import get_database
from app.services.nlp.resume_analyzer import analyze_resume
from app.services.nlp.structured_extractor import extract_structured_resume
from app.services.resume_parser import extract_text
from app.services.text_cleaner import clean_resume_text
from app.utils.file_validator import validate_file

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/resumes",
    tags=["Resume Management"],
)


@router.get("")
def list_resumes(limit: int = Query(default=20, ge=1, le=100)):
    db = get_database()
    cursor = (
        db.resumes.find(
            {},
            {
                "extracted_text": 0,  # Keep list payload fast & lightweight
            },
        )
        .sort("created_at", -1)
        .limit(limit)
    )

    resumes = []
    for doc in cursor:
        resumes.append(
            {
                "resume_id": str(doc["_id"]),
                "filename": doc.get("filename"),
                "file_type": doc.get("file_type"),
                "file_size": doc.get("file_size"),
                "status": doc.get("status", "uploaded"),
                "created_at": doc["created_at"].isoformat() if doc.get("created_at") else None,
            }
        )

    return {
        "count": len(resumes),
        "resumes": resumes,
    }


@router.get("/{resume_id}")
def get_resume(resume_id: str):
    if not ObjectId.is_valid(resume_id):
        raise HTTPException(status_code=400, detail="Invalid resume ID.")

    db = get_database()
    resume = db.resumes.find_one({"_id": ObjectId(resume_id)})
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")

    return {
        "resume_id": str(resume["_id"]),
        "filename": resume.get("filename"),
        "file_type": resume.get("file_type"),
        "file_size": resume.get("file_size"),
        "status": resume.get("status", "uploaded"),
        "extracted_text": resume.get("extracted_text", ""),
        "analysis_result": resume.get("analysis_result"),
        "structured_data": resume.get("structured_data"),
        "created_at": resume["created_at"].isoformat() if resume.get("created_at") else None,
    }


@router.post("/upload")
async def upload_resume(file: UploadFile = File(...)):
    # Step 1: Validate file
    content = await validate_file(file)

    filename = (file.filename or "").lower()
    extension = "." + filename.rsplit(".", 1)[-1] if "." in filename else ""

    # Step 2: Extract text
    try:
        extracted_text = extract_text(content, extension)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    except Exception:
        logger.exception("Document extraction failed for filename='%s'", file.filename)
        raise HTTPException(
            status_code=422,
            detail="Unable to process the uploaded document.",
        )

    # Step 3: Clean extracted text
    cleaned_text = clean_resume_text(extracted_text)
    if not cleaned_text:
        raise HTTPException(
            status_code=422,
            detail="No readable text found. The document may be scanned or empty.",
        )

    # Step 4: Store in MongoDB
    db = get_database()
    resume_data = {
        "user_id": None,
        "filename": file.filename,
        "file_type": extension.replace(".", ""),
        "file_size": len(content),
        "extracted_text": cleaned_text,
        "status": "uploaded",
        "created_at": datetime.now(timezone.utc),
    }
    result = db.resumes.insert_one(resume_data)

    # Step 5: Return response
    return {
        "message": "Resume uploaded successfully!",
        "resume_id": str(result.inserted_id),
        "filename": file.filename,
        "file_type": extension.replace(".", ""),
        "extracted_text": cleaned_text,
    }


@router.post("/{resume_id}/analyze")
@router.get("/{resume_id}/analyze", include_in_schema=False)
def analyze_uploaded_resume(resume_id: str):
    if not ObjectId.is_valid(resume_id):
        raise HTTPException(status_code=400, detail="Invalid resume ID.")

    db = get_database()
    resume = db.resumes.find_one({"_id": ObjectId(resume_id)})
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")

    extracted_text = (resume.get("extracted_text") or "").strip()
    if not extracted_text:
        raise HTTPException(status_code=400, detail="Resume text is empty.")

    try:
        result = analyze_resume(extracted_text)
    except Exception:
        logger.exception("NLP resume analysis failed for resume_id=%s", resume_id)
        raise HTTPException(status_code=500, detail="Resume analysis failed.")

    db.resumes.update_one(
        {"_id": ObjectId(resume_id)},
        {"$set": {"analysis_result": result, "status": "analyzed"}},
    )
    db.analysis_results.insert_one(
        {
            "resume_id": ObjectId(resume_id),
            "analysis_type": "nlp_analysis",
            "result": result,
            "created_at": datetime.now(timezone.utc),
        }
    )

    return {
        "message": "Resume analyzed successfully!",
        "resume_id": resume_id,
        "analysis_result": result,
    }


@router.post("/{resume_id}/structured-analysis")
def structured_analysis(resume_id: str):
    if not ObjectId.is_valid(resume_id):
        raise HTTPException(status_code=400, detail="Invalid resume ID.")

    db = get_database()
    resume = db.resumes.find_one({"_id": ObjectId(resume_id)})
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")

    extracted_text = (resume.get("extracted_text") or "").strip()
    if not extracted_text:
        raise HTTPException(status_code=400, detail="Resume text is empty.")

    try:
        structured_data = extract_structured_resume(extracted_text)
    except Exception:
        logger.exception("Structured extraction failed for resume_id=%s", resume_id)
        raise HTTPException(status_code=500, detail="Structured extraction failed.")

    db.resumes.update_one(
        {"_id": ObjectId(resume_id)},
        {"$set": {"structured_data": structured_data, "status": "structured"}},
    )
    db.analysis_results.insert_one(
        {
            "resume_id": ObjectId(resume_id),
            "analysis_type": "structured_extraction",
            "result": structured_data,
            "created_at": datetime.now(timezone.utc),
        }
    )

    return {
        "message": "Structured extraction completed successfully!",
        "resume_id": resume_id,
        "structured_data": structured_data,
    }