from bson import ObjectId
from bson.errors import InvalidId


def build_resume_query(resume_id: str) -> dict:
    """Match a resume document whether stored under ObjectId(_id) or string resume_id."""
    clean_id = resume_id.strip()
    clauses = [{"resume_id": clean_id}, {"_id": clean_id}]
    try:
        clauses.append({"_id": ObjectId(clean_id)})
    except (InvalidId, TypeError):
        pass
    return {"$or": clauses}


def serialize_doc(doc: dict | None) -> dict | None:
    """Convert MongoDB ObjectId fields into JSON-safe strings."""
    if not doc:
        return None
    serialized = dict(doc)
    if "_id" in serialized:
        serialized["resume_id"] = serialized.get("resume_id") or str(serialized["_id"])
        serialized["_id"] = str(serialized["_id"])
    return serialized