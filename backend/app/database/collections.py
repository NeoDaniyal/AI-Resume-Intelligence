import logging
from app.database.mongodb import get_database

logger = logging.getLogger(__name__)

COLLECTIONS = {
    "USERS": "users",
    "RESUMES": "resumes",
    "RESUME_VERSIONS": "resume_versions",
    "RESUME_DRAFTS": "resume_drafts",
    "JOB_DESCRIPTIONS": "job_descriptions",
    "ANALYSIS_RESULTS": "analysis_results",
    "RESUME_TEMPLATES": "resume_templates",
}


def initialize_collections() -> None:
    """Create required MongoDB collections and indexes idempotently."""
    db = get_database()
    existing = set(db.list_collection_names())

    for name in COLLECTIONS.values():
        if name not in existing:
            db.create_collection(name)

    try:
        db[COLLECTIONS["USERS"]].create_index("email", unique=True)
        db[COLLECTIONS["RESUMES"]].create_index([("user_id", 1), ("created_at", -1)])
        db[COLLECTIONS["RESUME_VERSIONS"]].create_index(
            [("resume_id", 1), ("version_number", -1)], unique=True
        )
        db[COLLECTIONS["RESUME_DRAFTS"]].create_index([("updated_at", -1)])
        db[COLLECTIONS["JOB_DESCRIPTIONS"]].create_index("user_id")
        db[COLLECTIONS["ANALYSIS_RESULTS"]].create_index(
            [("resume_id", 1), ("created_at", -1)]
        )
        logger.info("MongoDB collections and indexes verified.")
    except Exception as exc:
        logger.warning("Index verification warning: %s", exc)